import pandas as pd
import numpy as np
import joblib
import json

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. LOAD DATASET
# ============================================================

DATASET_PATH = "StudentPerformanceFactors.csv"

df = pd.read_csv(DATASET_PATH)

print("\n==============================================")
print("STUDENT PERFORMANCE PREDICTION")
print("==============================================")

print("\nDataset loaded successfully!")

print("Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())


# ============================================================
# 2. TARGET
# ============================================================

TARGET_COLUMN = "Exam_Score"

X = df.drop(columns=[TARGET_COLUMN])
y = df[TARGET_COLUMN]


print("\nTarget column:", TARGET_COLUMN)


# ============================================================
# 3. IDENTIFY FEATURE TYPES
# ============================================================

numeric_features = X.select_dtypes(
    include=["int64", "float64", "int32", "float32"]
).columns.tolist()

categorical_features = X.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()


print("\nNumeric features:")
print(numeric_features)

print("\nCategorical features:")
print(categorical_features)


# ============================================================
# 4. PREPROCESSING
# ============================================================

numeric_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)


categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            )
        )
    ]
)


preprocessor = ColumnTransformer(
    transformers=[
        (
            "numeric",
            numeric_pipeline,
            numeric_features
        ),
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        )
    ]
)


# ============================================================
# 5. TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)


print("\n==============================================")
print("DATA SPLIT")
print("==============================================")

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))


# ============================================================
# 6. DEFINE MODELS
# ============================================================

models = {

    "Linear Regression":
        LinearRegression(),

    "Decision Tree":
        DecisionTreeRegressor(
            random_state=42,
            max_depth=8
        ),

    "Random Forest":
        RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            max_depth=12,
            n_jobs=-1
        )
}


# ============================================================
# 7. TRAIN AND EVALUATE
# ============================================================

results = {}

trained_models = {}


print("\n==============================================")
print("MODEL TRAINING")
print("==============================================")


for name, algorithm in models.items():

    print(f"\nTraining {name}...")

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", algorithm)
        ]
    )

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    mse = mean_squared_error(
        y_test,
        predictions
    )

    rmse = np.sqrt(mse)

    r2 = r2_score(
        y_test,
        predictions
    )

    results[name] = {

        "MAE": round(float(mae), 4),

        "RMSE": round(float(rmse), 4),

        "R2": round(float(r2), 4)

    }

    trained_models[name] = pipeline


    print("MAE :", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R²  :", round(r2, 4))


# ============================================================
# 8. SELECT BEST MODEL
# ============================================================

best_model_name = max(
    results,
    key=lambda name: results[name]["R2"]
)

best_model = trained_models[
    best_model_name
]


print("\n==============================================")
print("MODEL COMPARISON")
print("==============================================")


for name, metrics in results.items():

    print(
        f"{name:20} "
        f"MAE={metrics['MAE']} | "
        f"RMSE={metrics['RMSE']} | "
        f"R²={metrics['R2']}"
    )


print("\nBest Model:", best_model_name)


# ============================================================
# 9. TRAIN BEST MODEL ON FULL DATASET
# ============================================================

print("\nTraining best model on full dataset...")

best_model.fit(X, y)

print("Final training completed!")


# ============================================================
# 10. SAVE MODEL
# ============================================================

joblib.dump(
    best_model,
    "model.pkl"
)


print("\nModel saved as: model.pkl")


# ============================================================
# 11. SAVE METRICS
# ============================================================

model_information = {

    "target": TARGET_COLUMN,

    "dataset_rows": int(df.shape[0]),

    "dataset_columns": int(df.shape[1]),

    "best_model": best_model_name,

    "features": X.columns.tolist(),

    "numeric_features": numeric_features,

    "categorical_features": categorical_features,

    "results": results

}


with open(
    "model_metrics.json",
    "w"
) as file:

    json.dump(
        model_information,
        file,
        indent=4
    )


print("Metrics saved as: model_metrics.json")


# ============================================================
# 12. COMPLETE
# ============================================================

print("\n==============================================")
print("PROJECT MODEL READY")
print("==============================================")

print("Dataset       :", df.shape)

print("Target        :", TARGET_COLUMN)

print("Best Model    :", best_model_name)

print("Model File    : model.pkl")

print("Metrics File  : model_metrics.json")

print("==============================================")