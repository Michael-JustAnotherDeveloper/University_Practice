import re
import unicodedata

CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
WHITESPACE_RE = re.compile(r"\s+")


def _clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text))
    text = CONTROL_CHARS_RE.sub(" ", text)
    return WHITESPACE_RE.sub(" ", text).strip()


def _first_sentence(text: str) -> str:
    return re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0].strip()


def prepare_target(raw_target: str) -> str:
    if not raw_target:
        return ""
    parts = [_clean_text(part) for part in str(raw_target).split("||")]
    parts = [p for p in parts if p]
    if len(parts) >= 2:
        short_part, full_part = parts[0], parts[1]
    else:
        full_part = parts[0]
        short_part = _first_sentence(full_part)
    return f"{short_part} || {full_part}"


def prepare_user_answer(raw_answer: str) -> str | None:
    cleaned = _clean_text(raw_answer)
    if not cleaned or not any(ch.isalnum() for ch in cleaned):
        return None
    return cleaned
