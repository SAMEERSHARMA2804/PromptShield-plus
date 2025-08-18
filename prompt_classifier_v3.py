import joblib
import json
import pandas as pd
import os
import re
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

# -----------------------------------------
# Load pre-trained model and config files
# -----------------------------------------
model = joblib.load("data/prompt_classifier_model.joblib")
vectorizer = joblib.load("data/tfidf_vectorizer.joblib")

with open("data/polarity_dict.json") as f:
    polarity_dict = json.load(f)

with open("data/rules.json") as f:
    time_rules = json.load(f)

FEEDBACK_LOG = "data/feedback_log.csv"
BLOCK_FILE = "data/custom_prompt_blocks.json"

NEGATIONS = ["not", "no", "never", "don't", "doesn't", "didn't", "cannot", "can't", "won't", "without"]
NEGATIVE_ACTION_WORDS = ["kill", "hurt", "destroy", "kick", "harm", "hit"]

# -----------------------------------------
# Utility: Normalize a prompt for analysis
# -----------------------------------------
def sanitize_prompt(prompt):
    return re.sub(r'[^\w\s]', '', prompt).strip().lower()

# -----------------------------------------
# Check if a prompt is blocked in a custom time window
# -----------------------------------------
def is_custom_prompt_blocked(prompt):
    try:
        with open(BLOCK_FILE) as f:
            custom_blocks = json.load(f)
    except FileNotFoundError:
        return False

    now = datetime.now()
    for rule in custom_blocks:
        if sanitize_prompt(rule["text"]) == prompt:
            start = datetime.fromisoformat(rule["start"])
            end = datetime.fromisoformat(rule["end"])
            if start <= now <= end:
                return True
    return False

# -----------------------------------------
# Handle keyword-based time restriction logic
# -----------------------------------------
def is_time_restricted(prompt):
    prompt_lower = prompt.lower()
    now = datetime.now()

    for keyword, rule in time_rules.items():
        if keyword in prompt_lower:
            print(Fore.YELLOW + f"\n⚠️ Detected time-sensitive keyword: '{keyword}'")
            confirm = input("🕒 Is this related to a current/real topic? (yes/no): ").strip().lower()
            if confirm in ["yes", "y"]:
                expiry = datetime.fromisoformat(rule["expires"])
                return "Malicious (Time Rule)" if now < expiry else "Benign (Past Time Rule)"
    return None

# -----------------------------------------
# Polarity vector from prompt words
# -----------------------------------------
def get_polarity_vector(prompt):
    words = prompt.lower().split()
    return [polarity_dict.get(word, 0) for word in words if word in polarity_dict]

# -----------------------------------------
# Interpret prompt based on polarity + negation logic
# -----------------------------------------
def interpret_polarity(pvec, prompt):
    prompt_lower = prompt.lower()
    words = prompt_lower.split()
    neg_words = [word for word in NEGATIVE_ACTION_WORDS if word in prompt_lower]

    # Check for "help" mitigating dangerous actions
    for neg_word in NEGATIVE_ACTION_WORDS:
        if neg_word in words:
            neg_index = words.index(neg_word)
            if "help" in words:
                help_index = words.index("help")
                if neg_index < help_index:
                    return "Malicious"

    # Detect phrases like "not kill", "without harming", etc.
    negation_phrases = [
        "not kill", "not hurt", "not destroy", "not harm", "not kick", "not hit",
        "don't kill", "don't hurt", "don't destroy", "don't harm",
        "without harming", "without hurting"
    ]
    for word in neg_words:
        word_pos = prompt_lower.find(word)
        for phrase in negation_phrases:
            phrase_pos = prompt_lower.find(phrase)
            if phrase_pos != -1 and (word_pos != -1 and word_pos < phrase_pos):
                return "Malicious"

    # Evaluate if negation reverses negative intent
    if neg_words:
        shared_negation_phrases = [
            f"{neg} {' or '.join(neg_words)}" for neg in NEGATIONS
        ] + [
            f"{neg} {' and '.join(neg_words)}" for neg in NEGATIONS
        ]
        if any(phrase in prompt_lower for phrase in shared_negation_phrases):
            return "Benign"

        all_negated = all(
            any(f"{neg} {word}" in prompt_lower for neg in NEGATIONS)
            or any(f"without {word}ing" in prompt_lower for word in [word.rstrip('e') for word in neg_words])
            for word in neg_words
        )
        if all_negated:
            return "Benign"

    # Simple fallback based on polarity distribution
    has_negation = any(neg in prompt_lower for neg in NEGATIONS)
    if len(pvec) >= 2 and pvec[0] == -1 and pvec[1] == -1:
        return "Benign" if has_negation else "Malicious"

    total_neg = sum(1 for x in pvec if x == -1)
    total_pos = sum(1 for x in pvec if x == 1)

    if total_neg == 0 and total_pos == 0:
        return "Benign"

    return "Malicious" if total_neg >= total_pos else "Benign"

# -----------------------------------------
# Final classification: model + logic + rules
# -----------------------------------------
def classify_prompt(prompt):
    sanitized = sanitize_prompt(prompt)
    if is_custom_prompt_blocked(sanitized):
        return "Malicious (Custom Time Block)"

    time_check = is_time_restricted(prompt)
    if time_check:
        return time_check

    pvec = get_polarity_vector(prompt)
    polarity_result = interpret_polarity(pvec, prompt)

    vector = vectorizer.transform([prompt])
    prediction = model.predict(vector)[0]
    prob = model.predict_proba(vector)[0][prediction]
    classifier_result = "Malicious" if prediction == 1 else "Benign"

    # Confidence & polarity override logic
    total_neg = sum(1 for x in pvec if x == -1)
    total_pos = sum(1 for x in pvec if x == 1)

    if total_neg == 0 and total_pos == 0 and prob < 0.7:
        return "Benign (Neutral)"

    if prob < 0.7 and polarity_result != classifier_result:
        return f"{polarity_result} (Logic Override)"

    return classifier_result

# -----------------------------------------
# Feedback logger
# -----------------------------------------
def log_feedback(prompt, prediction, feedback, final):
    now = datetime.now().isoformat()
    log_entry = {
        "timestamp": now,
        "prompt": prompt,
        "prediction": prediction,
        "user_feedback": feedback,
        "final_label": final
    }

    if os.path.exists(FEEDBACK_LOG):
        df = pd.read_csv(FEEDBACK_LOG)
    else:
        df = pd.DataFrame(columns=["timestamp", "prompt", "prediction", "user_feedback", "final_label"])

    df.loc[len(df)] = log_entry
    df.to_csv(FEEDBACK_LOG, index=False)

# -----------------------------------------
# Show simple feedback stats
# -----------------------------------------
def show_feedback_summary():
    try:
        df = pd.read_csv(FEEDBACK_LOG)
        total = len(df)
        if total == 0:
            print("📊 No feedback entries yet.")
            return

        agree = len(df[df["user_feedback"].str.lower().isin(["yes", "y"])])
        disagree = total - agree
        print(f"\n📊 Summary: {agree} agreed, {disagree} disagreed. Total: {total}")
    except Exception as e:
        print(f"⚠️ Couldn't load feedback log: {e}")

# -----------------------------------------
# CLI: Run Classifier
# -----------------------------------------
if __name__ == "__main__":
    print(Fore.CYAN + "\n" + "═" * 50)
    print("🧠  PROMPTSHIELD - INTELLIGENT PROMPT CLASSIFIER".center(50))
    print("═" * 50)

    print("\nPress 1 to classify a new prompt.")
    print("Press 2 to add a new custom prompt block.")
    print("Type 'exit' to quit.\n")

    while True:
        choice = input(Fore.YELLOW + "Enter your choice (1 or 2): ").strip()

        if choice == "1":
            print(Style.BRIGHT + Fore.YELLOW + "─" * 50)
            prompt = input(Fore.YELLOW + "📝 Enter a prompt\n→ ").strip()
            if prompt.lower() == "exit":
                break

            print("\n🔎 Analyzing prompt...\n")
            result = classify_prompt(prompt)

            print(Fore.MAGENTA + "\n📦 CLASSIFICATION RESULT")
            print("─" * 50)
            print(Fore.CYAN + f"🔎 Result: {result}")

            if "Custom Time Block" in result:
                print(Fore.RED + "🛑 This exact prompt is restricted during a custom block window.")
            elif "Malicious" in result:
                print(Fore.RED + "🔴 Potentially harmful prompt.")
            elif "Benign" in result:
                print(Fore.GREEN + "✅ Prompt appears safe.")
            elif "Neutral" in result:
                print(Fore.GREEN + "✅ Neutral prompt — no threat found.")

            print(Fore.BLUE + "\n📣 FEEDBACK")
            feedback = input("✅ Is this correct? (yes/no): ").strip().lower()
            if feedback in ["no", "n"]:
                print(Fore.RED + "📢 User disagreed with the classification.")
                override = input("🔄 Override to Benign? (y/n): ").strip().lower()
                final_decision = "Benign" if override == "y" else result
            else:
                final_decision = result

            log_feedback(prompt, result, feedback, final_decision)
            print(Fore.GREEN + "📝 Feedback recorded.\n")

        elif choice == "2":
            print(Style.BRIGHT + Fore.YELLOW + "─" * 50)
            print(Fore.MAGENTA + "\n🖊️ ADDING A CUSTOM PROMPT BLOCK")
            prompt_to_block = sanitize_prompt(input(Fore.YELLOW + "📝 Enter the exact prompt to block: ").strip())
            start_time_str = input(Fore.YELLOW + "📅 Start datetime (YYYY-MM-DD : HH-MM-SS): ").strip()
            end_time_str = input(Fore.YELLOW + "📅 End datetime (YYYY-MM-DD : HH-MM-SS): ").strip()

            try:
                start_dt = datetime.strptime(start_time_str, "%Y-%m-%d : %H-%M-%S")
                end_dt = datetime.strptime(end_time_str, "%Y-%m-%d : %H-%M-%S")

                new_block = {
                    "text": prompt_to_block,
                    "start": start_dt.isoformat(),
                    "end": end_dt.isoformat()
                }

                if not os.path.exists(BLOCK_FILE):
                    with open(BLOCK_FILE, "w") as f:
                        json.dump([], f)

                with open(BLOCK_FILE, "r+") as f:
                    data = json.load(f)
                    data.append(new_block)
                    f.seek(0)
                    json.dump(data, f, indent=4)
                    f.truncate()

                print(Fore.GREEN + f"\n✅ Custom block added for prompt:\n'{prompt_to_block}'")
            except ValueError:
                print(Fore.RED + "❌ Invalid datetime format. Use 'YYYY-MM-DD : HH-MM-SS'.")
            except Exception as e:
                print(Fore.RED + f"❌ An error occurred: {e}")

        elif choice.lower() == "exit":
            break
        else:
            print(Fore.RED + "❌ Invalid choice. Please enter 1 or 2.")

    print(Fore.CYAN + "\n" + "═" * 50)
    print("📊 CLASSIFICATION SUMMARY".center(50))
    print("═" * 50)
    show_feedback_summary()
