
from flask import Flask, render_template, request, jsonify
import pandas as pd
import joblib
import json
import os


app = Flask(__name__)


# ============================================================
# FILE PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "StudentPerformanceFactors.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
METRICS_PATH = os.path.join(BASE_DIR, "model_metrics.json")


# ============================================================
# CHECK REQUIRED FILES
# ============================================================

for file_path in [DATASET_PATH, MODEL_PATH, METRICS_PATH]:

    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"{file_path} not found. "
            f"Make sure the required file exists."
        )


# ============================================================
# LOAD DATASET
# ============================================================

df = pd.read_csv(DATASET_PATH)


# ============================================================
# LOAD MODEL
# ============================================================

model = joblib.load(MODEL_PATH)


# ============================================================
# LOAD MODEL METRICS
# ============================================================

with open(METRICS_PATH, "r") as file:
    metrics = json.load(file)


# ============================================================
# TARGET COLUMN
# ============================================================

TARGET_COLUMN = "Exam_Score"


# ============================================================
# FEATURE COLUMNS
# ============================================================

FEATURE_COLUMNS = [
    column
    for column in df.columns
    if column != TARGET_COLUMN
]


# ============================================================
# FEATURE INFORMATION
# ============================================================

feature_info = []

for column in FEATURE_COLUMNS:

    if pd.api.types.is_numeric_dtype(df[column]):

        feature_info.append({
            "name": column,
            "label": column.replace("_", " ").title(),
            "type": "number",
            "min": float(df[column].min()),
            "max": float(df[column].max()),
            "step": 1
        })

    else:

        options = sorted(
            df[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        feature_info.append({
            "name": column,
            "label": column.replace("_", " ").title(),
            "type": "select",
            "options": options
        })


# ============================================================
# ANALYTICS DATA
# ============================================================

analytics = {

    "students": int(len(df)),

    "average_score": round(
        float(df[TARGET_COLUMN].mean()),
        2
    ),

    "highest_score": int(
        df[TARGET_COLUMN].max()
    ),

    "lowest_score": int(
        df[TARGET_COLUMN].min()
    ),

    "average_hours": round(
        float(df["Hours_Studied"].mean()),
        2
    ),

    "average_attendance": round(
        float(df["Attendance"].mean()),
        2
    ),

    "score_distribution": {

        "below_60": int(
            (df[TARGET_COLUMN] < 60).sum()
        ),

        "60_69": int(
            (
                (df[TARGET_COLUMN] >= 60)
                & (df[TARGET_COLUMN] < 70)
            ).sum()
        ),

        "70_79": int(
            (
                (df[TARGET_COLUMN] >= 70)
                & (df[TARGET_COLUMN] < 80)
            ).sum()
        ),

        "80_89": int(
            (
                (df[TARGET_COLUMN] >= 80)
                & (df[TARGET_COLUMN] < 90)
            ).sum()
        ),

        "90_plus": int(
            (df[TARGET_COLUMN] >= 90).sum()
        )
    },

    "attendance_scores": (
        df[
            [
                "Attendance",
                TARGET_COLUMN
            ]
        ]
        .dropna()
        .head(500)
        .values
        .tolist()
    ),

    "study_scores": (
        df[
            [
                "Hours_Studied",
                TARGET_COLUMN
            ]
        ]
        .dropna()
        .head(500)
        .values
        .tolist()
    )
}


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        features=feature_info,
        metrics=metrics,
        dataset_rows=len(df),
        target=TARGET_COLUMN,
        analytics=analytics
    )


# ============================================================
# PREDICTION API
# ============================================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                "success": False,
                "error": "No input data received."
            }), 400


        input_data = {}


        # ----------------------------------------------------
        # PROCESS FEATURES
        # ----------------------------------------------------

        for column in FEATURE_COLUMNS:

            if column not in data:

                return jsonify({
                    "success": False,
                    "error": f"Missing feature: {column}"
                }), 400


            value = data[column]


            if value == "":

                return jsonify({
                    "success": False,
                    "error": f"Please provide {column}."
                }), 400


            if pd.api.types.is_numeric_dtype(df[column]):

                input_data[column] = float(value)

            else:

                input_data[column] = str(value)


        # ----------------------------------------------------
        # CREATE INPUT DATAFRAME
        # ----------------------------------------------------

        input_df = pd.DataFrame(
            [input_data],
            columns=FEATURE_COLUMNS
        )


        # ----------------------------------------------------
        # MODEL PREDICTION
        # ----------------------------------------------------

        predicted_score = model.predict(
            input_df
        )[0]


        predicted_score = max(
            0,
            min(
                100,
                round(
                    float(predicted_score),
                    2
                )
            )
        )


        # ----------------------------------------------------
        # PERFORMANCE LEVEL
        # ----------------------------------------------------

        if predicted_score >= 90:

            performance = "Excellent"

        elif predicted_score >= 80:

            performance = "Very Good"

        elif predicted_score >= 70:

            performance = "Good"

        elif predicted_score >= 60:

            performance = "Average"

        else:

            performance = "Needs Improvement"


        # ----------------------------------------------------
        # INPUT FACTORS
        # ----------------------------------------------------

        hours = float(
            input_data["Hours_Studied"]
        )

        attendance = float(
            input_data["Attendance"]
        )

        sleep = float(
            input_data["Sleep_Hours"]
        )

        previous = float(
            input_data["Previous_Scores"]
        )

        tutoring = float(
            input_data["Tutoring_Sessions"]
        )

        physical = float(
            input_data["Physical_Activity"]
        )


        # ----------------------------------------------------
        # RECOMMENDATIONS
        # ----------------------------------------------------

        recommendations = []


        if hours < 15:

            recommendations.append(
                "Increase focused study time gradually. "
                "Aim for consistent daily study sessions."
            )

        elif hours < 25:

            recommendations.append(
                "Your study time is moderate. "
                "Increasing focused study hours may improve performance."
            )

        else:

            recommendations.append(
                "Your study time is strong. "
                "Maintain consistency and avoid burnout."
            )


        if attendance < 75:

            recommendations.append(
                "Attendance is low. Improving class attendance "
                "can provide better learning continuity."
            )

        elif attendance < 90:

            recommendations.append(
                "Try to maintain attendance above 90% "
                "for stronger academic consistency."
            )

        else:

            recommendations.append(
                "Excellent attendance. Continue maintaining "
                "your regular attendance."
            )


        if sleep < 6:

            recommendations.append(
                "Increase sleep duration. Adequate sleep "
                "supports concentration and memory."
            )

        elif sleep >= 7:

            recommendations.append(
                "Your sleep duration is healthy. "
                "Maintain a consistent sleep schedule."
            )


        if previous < 60:

            recommendations.append(
                "Focus on strengthening foundational concepts "
                "from previous topics."
            )


        if tutoring == 0:

            recommendations.append(
                "Consider tutoring or peer learning when "
                "you need help with difficult topics."
            )


        if physical < 3:

            recommendations.append(
                "Include regular physical activity to support "
                "overall wellbeing and concentration."
            )


        recommendations = recommendations[:5]


        # ----------------------------------------------------
        # IMPORTANT FACTORS
        # ----------------------------------------------------

        factors = [

            {
                "name": "Attendance",
                "value": attendance
            },

            {
                "name": "Hours Studied",
                "value": hours
            },

            {
                "name": "Previous Score",
                "value": previous
            },

            {
                "name": "Sleep Hours",
                "value": sleep
            },

            {
                "name": "Tutoring Sessions",
                "value": tutoring
            }

        ]


        # ----------------------------------------------------
        # RESPONSE
        # ----------------------------------------------------

        return jsonify({

            "success": True,

            "prediction": predicted_score,

            "performance": performance,

            "recommendations": recommendations,

            "factors": factors

        })


    except Exception as error:

        print("Prediction error:", error)

        return jsonify({

            "success": False,

            "error": str(error)

        }), 500


# ============================================================
# DATASET ANALYTICS API
# ============================================================

@app.route("/analytics")
def analytics_api():

    return jsonify(analytics)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():

    return jsonify({

        "status": "online",

        "model": metrics.get(
            "best_model",
            "Unknown"
        ),

        "dataset": len(df)

    })


# ============================================================
# LOCAL DEVELOPMENT
# ============================================================

if __name__ == "__main__":

    host = os.environ.get(
        "HOST",
        "127.0.0.1"
    )

    port = int(
        os.environ.get(
            "PORT",
            8000
        )
    )

    app.run(
        host=host,
        port=port,
        debug=False
    )
