import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

from pathlib import Path

dataset_pth = Path(__file__).parent / "datasets" / "dataset.csv"

df = pd.read_csv(dataset_pth)

def prepare_text(row):
    return f"question {row['question']} answer {row['user_answer']}"


X = df.apply(prepare_text, axis=1)
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=30000,
        sublinear_tf=True,
        min_df=1,
        max_df=0.98,
        norm="l2"
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        solver="liblinear"
    ))
])

model.fit(X_train, y_train)
predictions = model.predict(X_test)
print(classification_report(y_test, predictions))

save_path = Path(__file__).parent.parent / "models" / "answer_classifier.pkl"

joblib.dump(model, save_path)
