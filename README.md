# PromptShield+

An educational machine-learning project that classifies text prompts as **benign** or **potentially malicious**. The repository includes a Streamlit demo, a TF-IDF + Logistic Regression baseline, supporting datasets, and earlier command-line experiments.

> **Important:** This is a learning and demonstration project, not a production security control. Text classifiers can miss attacks and incorrectly flag harmless prompts. Do not rely on it as the only protection for an LLM application.

## What is included

- Streamlit interface for entering a prompt and viewing its predicted class.
- TF-IDF text features with a Logistic Regression classifier.
- Training from the repository's **full_test_dataset.csv** when the Streamlit app starts.
- Earlier CLI experiments and rule-based prompt handling in separate scripts.

The current Streamlit app is the supported quick-start demo. It trains the baseline model from the CSV at startup; it does not load the serialized model files used by older scripts. The legacy CLI scripts refer to a separate data/ directory that is not included in the current repository snapshot, so they are retained as historical experiments rather than a verified run path.

## Run locally

### Requirements
- Python 3.9+
- pip

### Setup

    git clone https://github.com/SAMEERSHARMA2804/PromptShield-plus.git
    cd PromptShield-plus
    python -m venv .venv

Activate the environment:

**Windows PowerShell**

    .venv\Scripts\Activate.ps1

**macOS / Linux**

    source .venv/bin/activate

Install dependencies and start the app:

    pip install -r requirements.txt
    streamlit run streamlit_app.py

Open the local URL printed by Streamlit.

## How the current demo works

1. Reads **full_test_dataset.csv**.
2. Checks that the dataset contains **prompt** and **label** columns and both binary classes.
3. Builds a scikit-learn pipeline using **TfidfVectorizer** and **LogisticRegression**.
4. Fits the model on the repository dataset.
5. Predicts a class and displays the model's confidence for the entered text.

The confidence is the model's predicted probability, not a guarantee that the prompt is safe or unsafe.

## Repository structure

| File | Purpose |
|---|---|
| **streamlit_app.py** | Current Streamlit demonstration |
| **full_test_dataset.csv** | Prompt and binary-label data used by the demo |
| **requirements.txt** | Dependencies for the Streamlit demo |
| **prompt_classifier_v3.py**, **predict_prompt.py**, **test.py** | Earlier CLI / rule-based experiments |

## Limitations and next steps

- The demo uses a static repository dataset; it does not provide live threat intelligence.
- TF-IDF captures word patterns and may not understand intent, context, obfuscation, or multi-turn attacks.
- The displayed confidence can be poorly calibrated and should not be interpreted as a security score.
- A robust deployment would need held-out evaluation, adversarial testing, monitoring, human review, and defense-in-depth controls.

## License

See the repository's LICENSE file, if present.

## Quality checks

[![Python CI](https://github.com/SAMEERSHARMA2804/PromptShield-plus/actions/workflows/ci.yml/badge.svg)](https://github.com/SAMEERSHARMA2804/PromptShield-plus/actions/workflows/ci.yml)

Run the dataset integrity tests with `pip install pytest` followed by `pytest -q`. The checks verify the expected prompt/label columns and the presence of both binary classes. They do not establish adversarial robustness or production security.
