import re
import pymorphy3

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from functools import lru_cache

morph = pymorphy3.MorphAnalyzer()

def preprocess(text: str) -> str:
    stop_words = []

    text = text.lower()
    words = re.findall(r'[а-яa-z]+', text)
    result = []
    for word in words:
        lemma = morph.parse(word)[0].normal_form
        if lemma not in stop_words:
            result.append(lemma)

    return " ".join(result)


@lru_cache(maxsize=128)
def compare_text(input_text: str, expected_text: str) -> float:
    input_processed = preprocess(input_text)
    expected_processed = preprocess(expected_text)

    vectorizer = TfidfVectorizer()
    vectors  = vectorizer.fit_transform([
        input_processed,
        expected_processed
    ])

    similarity = cosine_similarity(
        vectors[0],
        vectors[1]
    )[0][0]
    return similarity
