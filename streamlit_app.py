from pathlib import Path

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "full_test_dataset.csv"

st.set_page_config(page_title="PromptShield+", page_icon="🛡️")
st.title("🛡️ PromptShield+")
st.write("An educational classifier that labels text prompts as benign or potentially malicious.")

@st.cache_resource
def load_model():
    if not DATA_PATH.exists():
        raise FileNotFoundError("full_test_dataset.csv is missing.")
    data = pd.read_csv(DATA_PATH)
    if not {"prompt", "label"}.issubset(data.columns):
        raise ValueError("Dataset must contain prompt and label columns.")
    data = data[["prompt", "label"]].dropna()
    data["prompt"] = data["prompt"].astype(str).str.strip()
    data["label"] = pd.to_numeric(data["label"], errors="coerce")
    data = data.dropna()
    data = data[data["label"].isin([0, 1])]
    if len(data) < 10 or data["label"].nunique() != 2:
        raise ValueError("Dataset needs at least 10 rows and both labels 0 and 1.")
    model = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", max_features=5000)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    model.fit(data["prompt"], data["label"].astype(int))
    return model, len(data)

try:
    model, row_count = load_model()
except Exception as exc:
    st.error("Could not prepare the prompt classifier.")
    st.caption(str(exc))
    st.stop()

st.caption(f"Model trained on {row_count:,} repository examples.")
prompt = st.text_area("Enter a prompt to classify", height=140, placeholder="Type or paste a prompt...")
if st.button("Classify prompt", type="primary"):
    if not prompt.strip():
        st.warning("Enter a prompt first.")
    else:
        label = int(model.predict([prompt])[0])
        probabilities = model.predict_proba([prompt])[0]
        confidence = float(max(probabilities))
        if label == 1:
            st.warning(f"Potentially malicious prompt — model confidence {confidence:.1%}")
        else:
            st.success(f"Benign prompt — model confidence {confidence:.1%}")
        st.caption("This is a text-pattern classifier, not a security guarantee. It can make mistakes and should not be used as the sole safety control.")
