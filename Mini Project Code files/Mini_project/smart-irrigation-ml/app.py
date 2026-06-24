from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
import pandas as pd
import joblib

from werkzeug.utils import secure_filename

from train_model import train_random_forest_model

ALLOWED_EXTENSIONS = {"csv"}

app = Flask(__name__)
app.secret_key = "super-secret-key"  # For flash messages, replace in production

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

os.makedirs(DATASET_DIR, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_current_dataset_path() -> str:
    return os.path.join(DATASET_DIR, "irrigation_dataset.csv")


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


def estimate_water_amount_and_suggestion(soil_moisture, temperature, humidity, rainfall, irrigation_decision):
    """
    Simple rule-based estimation for water amount and suggestions.
    This is intentionally interpretable for academic presentation.
    """
    soil_moisture = float(soil_moisture)
    temperature = float(temperature)
    humidity = float(humidity)
    rainfall = float(rainfall)

    if irrigation_decision == "No":
        amount_category = "Low"
        liters = 0
        suggestion = "No irrigation needed. Maintain current irrigation level."
        if rainfall > 20:
            suggestion = "Avoid irrigation due to sufficient recent rainfall."
        return amount_category, liters, suggestion

    score = 0
    if soil_moisture < 20:
        score += 2
    elif soil_moisture < 40:
        score += 1

    if temperature > 35:
        score += 2
    elif temperature > 28:
        score += 1

    if humidity < 40:
        score += 1

    if rainfall > 10:
        score -= 1

    if score <= 1:
        amount_category = "Low"
        liters = 10
        suggestion = "Light irrigation recommended. Maintain close monitoring."
    elif score == 2:
        amount_category = "Medium"
        liters = 25
        suggestion = "Moderate irrigation recommended to stabilize soil moisture."
    else:
        amount_category = "High"
        liters = 40
        suggestion = "Increase watering to prevent crop stress."

    if rainfall > 20:
        suggestion = "Reduce irrigation due to significant recent rainfall."

    return amount_category, liters, suggestion


@app.route("/")
def index():
    dataset_exists = os.path.exists(get_current_dataset_path())
    model_exists = os.path.exists(MODEL_PATH)
    return render_template(
        "index.html",
        dataset_exists=dataset_exists,
        model_exists=model_exists,
    )


@app.route("/upload", methods=["POST"])
def upload_dataset():
    if "file" not in request.files:
        flash("No file part in the request.", "danger")
        return redirect(url_for("index"))

    file = request.files["file"]

    if file.filename == "":
        flash("No file selected.", "danger")
        return redirect(url_for("index"))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = get_current_dataset_path()
        file.save(save_path)

        try:
            df = pd.read_csv(save_path)
        except Exception as e:
            flash(f"Error reading CSV: {e}", "danger")
            if os.path.exists(save_path):
                os.remove(save_path)
            return redirect(url_for("index"))

        required_columns = {
            "soil_moisture",
            "temperature",
            "humidity",
            "rainfall",
            "soil_type",
            "crop_type",
            "irrigation",
        }

        if not required_columns.issubset(set(df.columns.str.lower())):
            df.columns = [c.lower() for c in df.columns]
            if not required_columns.issubset(set(df.columns)):
                flash(
                    "Invalid CSV format. Required columns: "
                    "soil_moisture, temperature, humidity, rainfall, "
                    "soil_type, crop_type, irrigation.",
                    "danger",
                )
                if os.path.exists(save_path):
                    os.remove(save_path)
                return redirect(url_for("index"))
            else:
                df.to_csv(save_path, index=False)

        flash("Dataset uploaded successfully.", "success")
        return redirect(url_for("index"))

    flash("Invalid file type. Please upload a CSV file.", "danger")
    return redirect(url_for("index"))


@app.route("/train", methods=["POST"])
def train_model_route():
    dataset_path = get_current_dataset_path()
    if not os.path.exists(dataset_path):
        flash("No dataset found. Please upload a dataset first.", "danger")
        return redirect(url_for("index"))

    try:
        accuracy = train_random_forest_model(dataset_path, MODEL_PATH)
        flash(f"Model trained successfully. Validation accuracy: {accuracy:.2f}", "success")
    except Exception as e:
        flash(f"Error training model: {e}", "danger")

    return redirect(url_for("index"))


@app.route("/predict", methods=["GET", "POST"])
def predict():
    model_bundle = load_model()
    if model_bundle is None:
        flash("Model not trained yet. Please upload dataset and train the model.", "warning")
        return redirect(url_for("index"))

    prediction_result = None

    if request.method == "POST":
        try:
            soil_moisture = float(request.form.get("soil_moisture"))
            temperature = float(request.form.get("temperature"))
            humidity = float(request.form.get("humidity"))
            rainfall = float(request.form.get("rainfall"))

            soil_type = request.form.get("soil_type") or "Loam"
            crop_type = request.form.get("crop_type") or "Wheat"

            feature_cols = model_bundle["feature_cols"]
            input_data = pd.DataFrame(
                [[soil_moisture, temperature, humidity, rainfall, soil_type, crop_type]],
                columns=feature_cols,
            )

            model = model_bundle["model"]
            pred = model.predict(input_data)[0]
            irrigation_decision = "Yes" if int(pred) == 1 else "No"

            amount_category, liters, suggestion = estimate_water_amount_and_suggestion(
                soil_moisture, temperature, humidity, rainfall, irrigation_decision
            )

            prediction_result = {
                "irrigation_decision": irrigation_decision,
                "water_amount_category": amount_category,
                "estimated_liters": liters,
                "suggestion": suggestion,
                "inputs": {
                    "soil_moisture": soil_moisture,
                    "temperature": temperature,
                    "humidity": humidity,
                    "rainfall": rainfall,
                    "soil_type": soil_type,
                    "crop_type": crop_type,
                },
            }

        except ValueError:
            flash("Invalid numeric input. Please enter valid numbers.", "danger")
        except Exception as e:
            flash(f"Error during prediction: {e}", "danger")

    return render_template("index.html", prediction_result=prediction_result, page="prediction")


@app.route("/dashboard")
def dashboard():
    dataset_path = get_current_dataset_path()
    if not os.path.exists(dataset_path):
        flash("No dataset found. Please upload dataset first.", "warning")
        return redirect(url_for("index"))

    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        flash(f"Error reading dataset: {e}", "danger")
        return redirect(url_for("index"))

    df.columns = [c.lower() for c in df.columns]

    soil_moisture = df["soil_moisture"].tolist()

    df["temp_bucket"] = pd.cut(df["temperature"], bins=5)
    temp_agg = df.groupby("temp_bucket")["irrigation"].mean().reset_index()
    temp_labels = temp_agg["temp_bucket"].astype(str).tolist()
    temp_irrigation_rates = temp_agg["irrigation"].round(2).tolist()

    df["humidity_bucket"] = pd.cut(df["humidity"], bins=5)
    hum_agg = df.groupby("humidity_bucket")["irrigation"].mean().reset_index()
    hum_labels = hum_agg["humidity_bucket"].astype(str).tolist()
    hum_irrigation_rates = hum_agg["irrigation"].round(2).tolist()

    numeric_cols = ["soil_moisture", "temperature", "humidity", "rainfall", "irrigation"]
    corr = df[numeric_cols].corr().round(2)
    corr_labels = numeric_cols
    corr_matrix = corr.values.tolist()

    chart_data = {
        "soil_moisture": soil_moisture,
        "temp_labels": temp_labels,
        "temp_irrigation_rates": temp_irrigation_rates,
        "hum_labels": hum_labels,
        "hum_irrigation_rates": hum_irrigation_rates,
        "corr_labels": corr_labels,
        "corr_matrix": corr_matrix,
    }

    return render_template("dashboard.html", chart_data=chart_data)


@app.route("/chart-data")
def chart_data_api():
    dataset_path = get_current_dataset_path()
    if not os.path.exists(dataset_path):
        return jsonify({"error": "Dataset not found"}), 404

    df = pd.read_csv(dataset_path)
    df.columns = [c.lower() for c in df.columns]
    numeric_cols = ["soil_moisture", "temperature", "humidity", "rainfall", "irrigation"]
    corr = df[numeric_cols].corr().round(2)

    return jsonify({
        "soil_moisture": df["soil_moisture"].tolist(),
        "corr_labels": numeric_cols,
        "corr_matrix": corr.values.tolist(),
    })


if __name__ == "__main__":
    app.run(debug=True)

