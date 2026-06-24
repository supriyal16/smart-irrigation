import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import accuracy_score


def train_random_forest_model(dataset_path: str, model_path: str) -> float:
    """
    Train a Random Forest Classifier on the irrigation dataset.
    Saves a model bundle (model + feature_cols) using joblib.
    Returns validation accuracy for display.
    """
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")

    df = pd.read_csv(dataset_path)

    df.columns = [c.lower() for c in df.columns]

    required_columns = [
        "soil_moisture",
        "temperature",
        "humidity",
        "rainfall",
        "soil_type",
        "crop_type",
        "irrigation",
    ]
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in dataset: {missing}")

    df = df.dropna(subset=["irrigation"])

    df["soil_moisture"] = df["soil_moisture"].fillna(df["soil_moisture"].median())
    df["temperature"] = df["temperature"].fillna(df["temperature"].median())
    df["humidity"] = df["humidity"].fillna(df["humidity"].median())
    df["rainfall"] = df["rainfall"].fillna(0)

    df["soil_type"] = df["soil_type"].fillna("Loam")
    df["crop_type"] = df["crop_type"].fillna("Wheat")

    feature_cols = [
        "soil_moisture",
        "temperature",
        "humidity",
        "rainfall",
        "soil_type",
        "crop_type",
    ]
    X = df[feature_cols]
    y = df["irrigation"].astype(int)

    numeric_features = ["soil_moisture", "temperature", "humidity", "rainfall"]
    categorical_features = ["soil_type", "crop_type"]

    numeric_transformer = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )

    clf = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=200,
                    random_state=42,
                    class_weight="balanced",
                ),
            ),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    model_bundle = {
        "model": clf,
        "feature_cols": feature_cols,
    }
    joblib.dump(model_bundle, model_path)

    return acc


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATASET_PATH = os.path.join(BASE_DIR, "dataset", "irrigation_dataset.csv")
    MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

    accuracy = train_random_forest_model(DATASET_PATH, MODEL_PATH)
    print(f"Model trained. Validation accuracy: {accuracy:.2f}")

