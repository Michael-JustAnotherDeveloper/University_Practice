import pandas as pd
import joblib

from sklearn.model_selection import train_test_split, cross_val_predict, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import classification_report, accuracy_score


df = pd.read_csv("datasets/classes_40h_full.csv")

df = df.sample(frac=1, random_state=43).reset_index(drop=True)

df = df[["user_answer", "topic", "label"]]


df = df.dropna()


df["user_answer"] = df["user_answer"].astype(str)
df["topic"] = df["topic"].astype(str)
df["label"] = df["label"].astype(str)

df["text"] = df["topic"] + " " + df["user_answer"]

X = df["text"]
y = df["label"]


"""
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)"""


# Создаем Pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            analyzer="word",
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            C=1.0,
            random_state=42
        )
    )
])


model.fit(X, y)


# y_pred = model.predict(X_test)

"""print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification report:")
print(classification_report(y_test, y_pred))"""

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
y_pred_cv = cross_val_predict(model, X, y, cv=cv)
print(classification_report(y, y_pred_cv))


joblib.dump(model, "text_classifier.pkl")

print("\nМодель сохранена: text_classifier.pkl")
