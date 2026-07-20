from flask import (
    Flask,
    render_template,
    request,
    send_file,
    redirect,
    url_for
)

import csv
import joblib
import os
import time

from database import (
    initialize_database,
    save_prediction,
    get_all_predictions,
    get_dashboard_statistics,
    export_predictions,
    delete_prediction,
    get_species_distribution
)

app = Flask(__name__)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "iris_model.pkl")


model = joblib.load(MODEL_PATH)

initialize_database()


FLOWER_DETAILS = {
    "setosa": {
        "display_name": "Iris Setosa",
        "emoji": "🌸",
        "description": (
            "Iris Setosa generally has small petals, broad sepals, "
            "and clearly distinguishable flower measurements."
        ),
        "characteristics": [
            "Small petal length and width",
            "Relatively broad sepals",
            "Usually easy for the model to classify",
            "Commonly associated with cooler regions"
        ]
    },
    "versicolor": {
        "display_name": "Iris Versicolor",
        "emoji": "🌺",
        "description": (
            "Iris Versicolor usually has medium-sized petals and "
            "measurements that lie between Setosa and Virginica."
        ),
        "characteristics": [
            "Medium petal length and width",
            "Balanced sepal measurements",
            "Often overlaps slightly with Virginica",
            "Typically has blue-violet flowers"
        ]
    },
    "virginica": {
        "display_name": "Iris Virginica",
        "emoji": "🌷",
        "description": (
            "Iris Virginica generally has the largest petals and "
            "higher petal measurements among the three Iris species."
        ),
        "characteristics": [
            "Large petal length and width",
            "Usually larger overall measurements",
            "Elegant and prominent flower structure",
            "Can overlap with Versicolor in some cases"
        ]
    }
}


def parse_positive_number(value, field_name):
    """Convert a form value into a positive float."""

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{field_name} must be a valid numeric value."
        )

    if number <= 0:
        raise ValueError(
            f"{field_name} must be greater than zero."
        )

    return number


def normalize_prediction(prediction):
    """
    Convert numeric or string model predictions into:
    setosa, versicolor, or virginica.
    """

    class_mapping = {
        0: "setosa",
        1: "versicolor",
        2: "virginica",
        "0": "setosa",
        "1": "versicolor",
        "2": "virginica"
    }

    if prediction in class_mapping:
        return class_mapping[prediction]

    prediction_text = str(prediction).strip().lower()
    prediction_text = prediction_text.replace("iris-", "")
    prediction_text = prediction_text.replace("iris_", "")
    prediction_text = prediction_text.replace("iris ", "")

    if prediction_text in FLOWER_DETAILS:
        return prediction_text

    raise ValueError(
        f"Unsupported model prediction: {prediction}"
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    form_values = {
        "sepal_length": request.form.get("sepal_length", ""),
        "sepal_width": request.form.get("sepal_width", ""),
        "petal_length": request.form.get("petal_length", ""),
        "petal_width": request.form.get("petal_width", "")
    }

    try:
        sepal_length = parse_positive_number(
            form_values["sepal_length"],
            "Sepal length"
        )

        sepal_width = parse_positive_number(
            form_values["sepal_width"],
            "Sepal width"
        )

        petal_length = parse_positive_number(
            form_values["petal_length"],
            "Petal length"
        )

        petal_width = parse_positive_number(
            form_values["petal_width"],
            "Petal width"
        )

        features = [[
            sepal_length,
            sepal_width,
            petal_length,
            petal_width
        ]]

        start_time = time.perf_counter()
        raw_prediction = model.predict(features)[0]

        confidence = None

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(features)[0]
            confidence = round(float(max(probabilities)) * 100, 2)

        prediction_time = time.perf_counter() - start_time

        species_key = normalize_prediction(raw_prediction)
        flower = FLOWER_DETAILS[species_key]
        model_name = type(model).__name__

        prediction_result = {
            "species": flower["display_name"],
            "species_key": species_key,
            "emoji": flower["emoji"],
            "description": flower["description"],
            "characteristics": flower["characteristics"],
            "confidence": confidence,
            "model_name": model_name,
            "prediction_time": f"{prediction_time:.5f}",
            "measurements": {
                "Sepal Length": sepal_length,
                "Sepal Width": sepal_width,
                "Petal Length": petal_length,
                "Petal Width": petal_width
            }
        }

        save_prediction(
            sepal_length=sepal_length,
            sepal_width=sepal_width,
            petal_length=petal_length,
            petal_width=petal_width,
            predicted_species=flower["display_name"],
            confidence=confidence,
            model_name=model_name,
            prediction_time=prediction_time
        )

        return render_template(
            "index.html",
            prediction_result=prediction_result,
            form_values=form_values
        )

    except ValueError as error:
        return render_template(
            "index.html",
            error_message=str(error),
            form_values=form_values
        )

    except Exception:
        app.logger.exception("Unexpected prediction error")

        return render_template(
            "index.html",
            error_message=(
                "An unexpected error occurred while making the "
                "prediction. Please try again."
            ),
            form_values=form_values
        )


@app.route("/history")
def history():
    predictions = get_all_predictions()
    statistics = get_dashboard_statistics()
    species_distribution = get_species_distribution()

    chart_labels = []
    chart_values = []

    for row in species_distribution:
        chart_labels.append(row["predicted_species"])
        chart_values.append(row["total"])

    return render_template(
        "history.html",
        predictions=predictions,
        statistics=statistics,
        chart_labels=chart_labels,
        chart_values=chart_values
    )

@app.route("/export")
def export_csv():
    predictions = export_predictions()
    csv_file = os.path.join(BASE_DIR, "predictions.csv")

    with open(
        csv_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.writer(file)

        writer.writerow([
            "Date",
            "Species",
            "Confidence",
            "Model",
            "Prediction Time"
        ])

        for row in predictions:
            writer.writerow([
                row["created_at"],
                row["predicted_species"],
                row["confidence"],
                row["model_name"],
                row["prediction_time"]
            ])

    return send_file(
        csv_file,
        as_attachment=True,
        download_name="predictions.csv"
    )


@app.route("/delete/<int:prediction_id>", methods=["POST"])
def delete_prediction_route(prediction_id):
    delete_prediction(prediction_id)
    return redirect(url_for("history"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)