import sqlite3
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "predictions.db")


def get_database_connection():
    """
    Create and return a SQLite database connection.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """
    Create the predictions table if it does not already exist.
    """

    connection = get_database_connection()

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            sepal_length REAL NOT NULL,
            sepal_width REAL NOT NULL,
            petal_length REAL NOT NULL,
            petal_width REAL NOT NULL,

            predicted_species TEXT NOT NULL,
            confidence REAL,
            model_name TEXT NOT NULL,
            prediction_time REAL NOT NULL,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def save_prediction(
    sepal_length,
    sepal_width,
    petal_length,
    petal_width,
    predicted_species,
    confidence,
    model_name,
    prediction_time
):
    """
    Save one prediction record in the database.
    """

    connection = get_database_connection()

    connection.execute(
        """
        INSERT INTO predictions (
            sepal_length,
            sepal_width,
            petal_length,
            petal_width,
            predicted_species,
            confidence,
            model_name,
            prediction_time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            sepal_length,
            sepal_width,
            petal_length,
            petal_width,
            predicted_species,
            confidence,
            model_name,
            prediction_time
        )
    )

    connection.commit()
    connection.close()


def get_all_predictions():
    """
    Return all saved predictions, newest first.
    """

    connection = get_database_connection()

    predictions = connection.execute(
        """
        SELECT *
        FROM predictions
        ORDER BY created_at DESC, id DESC
        """
    ).fetchall()

    connection.close()

    return predictions


def get_dashboard_statistics():
    """
    Calculate dashboard statistics.
    """

    connection = get_database_connection()

    total_predictions = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM predictions
        """
    ).fetchone()["total"]

    average_confidence = connection.execute(
        """
        SELECT AVG(confidence) AS average
        FROM predictions
        WHERE confidence IS NOT NULL
        """
    ).fetchone()["average"]

    most_predicted_row = connection.execute(
        """
        SELECT
            predicted_species,
            COUNT(*) AS prediction_count
        FROM predictions
        GROUP BY predicted_species
        ORDER BY prediction_count DESC
        LIMIT 1
        """
    ).fetchone()

    connection.close()

    most_predicted_species = None

    if most_predicted_row:
        most_predicted_species = (
            most_predicted_row["predicted_species"]
        )

    return {
        "total_predictions": total_predictions,
        "average_confidence": average_confidence,
        "most_predicted_species": most_predicted_species
    }
def export_predictions():
    connection = get_database_connection()

    predictions = connection.execute(
        """
        SELECT *
        FROM predictions
        ORDER BY created_at DESC
        """
    ).fetchall()

    connection.close()

    return predictions


def delete_prediction(prediction_id):
    connection = get_database_connection()

    connection.execute(
        """
        DELETE FROM predictions
        WHERE id = ?
        """,
        (prediction_id,)
    )

    connection.commit()
    connection.close()


def get_species_distribution():
    connection = get_database_connection()

    rows = connection.execute(
        """
        SELECT
            predicted_species,
            COUNT(*) AS total
        FROM predictions
        GROUP BY predicted_species
        ORDER BY total DESC
        """
    ).fetchall()

    connection.close()

    return rows