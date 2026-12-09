from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

ROOT_DIR = Path(__file__).resolve().parent
DATASET_PATH = ROOT_DIR / "full_test_dataset.csv"
MODEL_PATH = ROOT_DIR / "prompt_classifier_model.joblib"
VECTORIZER_PATH = ROOT_DIR / "tfidf_vectorizer.joblib"


def main():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    df = pd.read_csv(DATASET_PATH)
    if not {"prompt", "label"}.issubset(df.columns):
        raise ValueError("Dataset must contain prompt and label columns.")

    df = df[["prompt", "label"]].dropna()
    df["prompt"] = df["prompt"].astype(str).str.strip()
    df["label"] = pd.to_numeric(df["label"], errors="coerce")
    df = df.dropna()
    df = df[df["label"].isin([0, 1])]
    if len(df) < 10 or df["label"].nunique() != 2:
        raise ValueError("Need at least 10 prompts and both labels 0 and 1.")

    X_train, X_test, y_train, y_test = train_test_split(
        df["prompt"], df["label"].astype(int),
        test_size=0.2, random_state=42, stratify=df["label"].astype(int)
    )

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    model.fit(X_train_vec, y_train)
    predictions = model.predict(X_test_vec)

    print(classification_report(y_test, predictions, labels=[0, 1], target_names=["Benign", "Malicious"], zero_division=0))
    print(f"Accuracy: {accuracy_score(y_test, predictions):.4f}")

    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"Saved model: {MODEL_PATH}")
    print(f"Saved vectorizer: {VECTORIZER_PATH}")


if __name__ == "__main__":
    main()
