"""Indian currency, date, GSTIN, and compliance formatting utilities."""

from __future__ import annotations

import re
import pandas as pd

GSTIN_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$")

GST_STATE_CODES: dict[str, str] = {
    "01": "Jammu & Kashmir",
    "02": "Himachal Pradesh",
    "03": "Punjab",
    "04": "Chandigarh",
    "05": "Uttarakhand",
    "06": "Haryana",
    "07": "Delhi",
    "08": "Rajasthan",
    "09": "Uttar Pradesh",
    "10": "Bihar",
    "11": "Sikkim",
    "12": "Arunachal Pradesh",
    "13": "Nagaland",
    "14": "Manipur",
    "15": "Mizoram",
    "16": "Tripura",
    "17": "Meghalaya",
    "18": "Assam",
    "19": "West Bengal",
    "20": "Jharkhand",
    "21": "Odisha",
    "22": "Chhattisgarh",
    "23": "Madhya Pradesh",
    "24": "Gujarat",
    "26": "Dadra & Nagar Haveli and Daman & Diu",
    "27": "Maharashtra",
    "29": "Karnataka",
    "30": "Goa",
    "31": "Lakshadweep",
    "32": "Kerala",
    "33": "Tamil Nadu",
    "34": "Puducherry",
    "35": "Andaman & Nicobar Islands",
    "36": "Telangana",
    "37": "Andhra Pradesh",
    "38": "Ladakh",
}

EWAY_BILL_THRESHOLD_INR = 50_000.0
MSME_PAYMENT_LIMIT_DAYS = 45.0


def _group_indian_integer(int_str: str) -> str:
    """Group digits using the Indian numbering system (xx,xx,xxx)."""
    if len(int_str) <= 3:
        return int_str
    last_three = int_str[-3:]
    rest = int_str[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    return ",".join(reversed(groups)) + "," + last_three


def format_inr(value: float | int | None, decimals: int = 2, compact: bool = False) -> str:
    """Format a numeric amount in INR (₹) using Indian Lakhs/Crores grouping."""
    if value is None or pd.isna(value):
        return "—"

    num = float(value)
    sign = "-" if num < 0 else ""
    abs_num = abs(num)

    if compact:
        if abs_num >= 1e7:
            return f"{sign}₹{abs_num / 1e7:,.2f} Cr"
        if abs_num >= 1e5:
            return f"{sign}₹{abs_num / 1e5:,.2f} L"
        formatted_int = _group_indian_integer(f"{round(abs_num):d}")
        return f"{sign}₹{formatted_int}"

    rounded = f"{abs_num:.{decimals}f}"
    if "." in rounded:
        int_part, frac_part = rounded.split(".", 1)
        return f"{sign}₹{_group_indian_integer(int_part)}.{frac_part}"
    return f"{sign}₹{_group_indian_integer(rounded)}"


def format_date_in(value: object) -> str:
    """Format a date string or Timestamp to Indian DD-MM-YYYY format."""
    if value is None or pd.isna(value):
        return "—"
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return str(value)
    return parsed.strftime("%d-%m-%Y")


def validate_gstin(gstin: str) -> tuple[bool, str]:
    """Validate a 15-character Indian GSTIN and return (is_valid, status_detail)."""
    cleaned = gstin.strip().upper()
    if not cleaned:
        return True, "Not provided"
    if not GSTIN_PATTERN.match(cleaned):
        return False, "Invalid 15-char GSTIN format"
    state_code = cleaned[:2]
    state_name = GST_STATE_CODES.get(state_code)
    if state_name is None:
        return False, f"Unknown state code ({state_code})"
    return True, f"Valid · {state_name} ({state_code})"


def compute_gst_breakdown(
    taxable_amount: float, gst_rate_pct: float, supply_type: str
) -> dict[str, float]:
    """Compute CGST/SGST or IGST tax split for an Indian B2B invoice."""
    total_tax = taxable_amount * (gst_rate_pct / 100.0)
    if supply_type.startswith("Intra"):
        cgst = total_tax / 2.0
        sgst = total_tax / 2.0
        igst = 0.0
    else:
        cgst = 0.0
        sgst = 0.0
        igst = total_tax
    return {
        "cgst": cgst,
        "sgst": sgst,
        "igst": igst,
        "total_tax": total_tax,
        "gross_total": taxable_amount + total_tax,
    }
