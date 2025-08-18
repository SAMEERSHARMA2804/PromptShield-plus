# predict_prompt.py — Classify prompts as Benign or Malicious

import joblib

# Load trained model + vectorizer
model = joblib.load("data/prompt_classifier_model.joblib")
vectorizer = joblib.load("data/tfidf_vectorizer.joblib")

def classify_prompt(text):
    """
    Predicts whether a given prompt is benign or malicious.
    """
    vec = vectorizer.transform([text])
    pred = model.predict(vec)[0]
    return "Malicious" if pred == 1 else "Benign"

if __name__ == "__main__":
    print("🛡️  PromptShield CLI — type 'exit' to quit\n")

    while True:
        prompt = input("📝 Enter a prompt: ").strip()

        if prompt.lower() == "exit":
            print("👋 Done for now. Catch you later.")
            break

        label = classify_prompt(prompt)
        print(f"🔍 Prediction: {label}")

        feedback = input("🤔 Does that seem right? (yes/no): ").strip().lower()

        if feedback in ("yes", "y"):
            print("👍 Cool, thanks for confirming.")
        elif feedback in ("no", "n"):
            print("📝 Got it. Appreciate the feedback — we'll keep learning.")
        else:
            print("⚠️  Please reply with 'yes' or 'no'.")
