from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from config.config import MODEL_PATH
from ml.preparing import prepare_target, prepare_user_answer

MAX_LEN = 256
THRESHOLD = 0.5


@lru_cache(maxsize=1)
def _session() -> ort.InferenceSession:
    if not MODEL_PATH:
        raise RuntimeError("MODEL_PATH is not configured")
    return ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])


@lru_cache(maxsize=1)
def _tokenizer() -> Tokenizer:
    if not MODEL_PATH:
        raise RuntimeError("MODEL_PATH is not configured")
    tokenizer_path = Path(MODEL_PATH).parent / "tokenizer.json"
    tok = Tokenizer.from_file(str(tokenizer_path))
    tok.enable_truncation(max_length=MAX_LEN)
    tok.enable_padding(length=MAX_LEN, pad_id=0, pad_type_id=0, pad_token="[PAD]")
    return tok


def predict(target_answer: str, user_answer: str) -> dict[str, Any]:
    target = prepare_target(target_answer)
    answer = prepare_user_answer(user_answer)
    if not target or answer is None:
        return {"probability": 0.0, "label": 0}

    enc = _tokenizer().encode(f"Цель: {target}", f"Ответ: {answer}")
    feed = {
        "input_ids": np.asarray([enc.ids], dtype=np.int64),
        "attention_mask": np.asarray([enc.attention_mask], dtype=np.int64),
        "token_type_ids": np.asarray([enc.type_ids], dtype=np.int64),
    }
    logits = _session().run(None, feed)[0].reshape(-1)[0]
    probability = float(1.0 / (1.0 + np.exp(-float(logits))))
    return {
        "probability": probability,
        "label": int(probability >= THRESHOLD),
    }
