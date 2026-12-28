import joblib
from typing import Any

from config.config import MODEL_PATH

with open(MODEL_PATH, "rb") as file:
    _model = joblib.load(file)


def predict(text: str) -> dict[str | Any]:
    probability = _model.predict_proba([text])[0]
    idx = probability.argmax()
    return {
        "label": int(_model.classes_[idx]),
        "confidence": float(probability[idx]),
    }