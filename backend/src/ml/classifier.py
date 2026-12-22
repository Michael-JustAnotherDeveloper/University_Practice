from functools import lru_cache
from typing import Any
import joblib

from config.config import MODEL_PATH

_model = joblib.load(MODEL_PATH)


@lru_cache(maxsize=128)
def predict(question: str, user_answer: str) -> dict[str, Any]:

    text = f"question {question} answer {user_answer}"
    prediction = _model.predict([text])[0]
    prob = _model.predict_proba([text])[0]
    classes = _model.classes_

    return {
        "label": prediction,
        "probability": float(prob.max()),
        "probabilities": {cls: float(p) for cls, p in zip(classes, prob)},
    }

