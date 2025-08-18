# Basic training pipeline for prompt classification
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
import joblib

# ---- Config ----
DATASET_PATH = "data/full_test_dataset.csv"
MODEL_DIR = "data"

# Ensure the output directory exists
os.makedirs(MODEL_DIR, exist_ok=True)

print(f"📂 Loading dataset from: {DATASET_PATH}")

try:
    df = pd.read_csv(DATASET_PATH)

    # Separate the text and labels
    X = df["prompt"]
    y = df["label"]  # 0 = benign, 1 = malicious

    print(f"✅ Loaded {len(df)} samples")

    # Train/test split
    print("🔀 Splitting data (80% train / 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Vectorize text with TF-IDF
    print("🔧 Vectorizing prompts...")
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    print("✅ TF-IDF vectorization done.")

    # Train a simple Logistic Regression model
    print("🧠 Training logistic regression model...")
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train_vec, y_train)

    print("✅ Model trained.")

    # Evaluate on test set
    print("\n📊 Evaluation Results:")
    y_pred = model.predict(X_test_vec)
    print(classification_report(y_test, y_pred, target_names=["Benign", "Malicious"]))
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")

    # Save model and vectorizer
    model_path = os.path.join(MODEL_DIR, "prompt_classifier_model.joblib")
    vec_path = os.path.join(MODEL_DIR, "tfidf_vectorizer.joblib")

    print("\n💾 Saving model + vectorizer...")
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vec_path)

    print(f"✅ Model saved to: {model_path}")
    print(f"✅ Vectorizer saved to: {vec_path}")

except FileNotFoundError:
    print(f"❌ File not found: {DATASET_PATH}")
    print("Make sure you've generated the dataset before running this.")
except Exception as e:
    print(f"⚠️ Something went wrong: {e}")
