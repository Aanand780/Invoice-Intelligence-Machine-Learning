import joblib
import json
from pathlib import Path

from data_preprocessing import load_invoice_data, prepare_features, split_data
from model_evaluation import (
    train_linear_regression,
    train_decision_tree,
    train_random_forest,
    evaluate_model
)


def main():
    # Resolve paths relative to project root regardless of working directory
    project_root = Path(__file__).resolve().parent.parent
    db_path = project_root / "data" / "inventory.db"
    model_dir = project_root / "models"
    model_dir.mkdir(parents=True, exist_ok=True)

    # Load and prepare dataset
    df = load_invoice_data(str(db_path))
    X, y = prepare_features(df)
    X_train, X_test, y_train, y_test = split_data(X, y)

    # Train regression models
    lr_model = train_linear_regression(X_train, y_train)
    dt_model = train_decision_tree(X_train, y_train)
    rf_model = train_random_forest(X_train, y_train)

    # Evaluate model performance
    results = []
    results.append(evaluate_model(lr_model, X_test, y_test, "Linear Regression"))
    results.append(evaluate_model(dt_model, X_test, y_test, "Decision Tree Regression"))
    results.append(evaluate_model(rf_model, X_test, y_test, "Random Forest Regression"))

    # Select model with the lowest MAE
    # FIX: Corrected "lamba" to "lambda"
    best_model_info = min(results, key=lambda x: x["mae"])
    best_model_name = best_model_info["model_name"]

    best_model_map = {
        "Linear Regression": lr_model,
        "Decision Tree Regression": dt_model,
        "Random Forest Regression": rf_model
    }
    best_model = best_model_map[best_model_name]
    
    # Save model evaluation results
    results_path = model_dir / "model_results.json"
    with open(results_path, "w") as file:
        json.dump(results, file, indent=4)
        
    print(f"Evaluation results saved: {results_path}")

    # Save the best-performing model
    model_path = model_dir / "predict_freight_model.pkl"
    joblib.dump(best_model, model_path)

    print(f"\nBest model saved: {best_model_name}")
    print(f"Model path: {model_path}")


# Execute main function
if __name__ == "__main__":
    main()