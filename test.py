import os
import json
import re
from datetime import datetime
from colorama import Fore, Style, init

# Initialize colorama for terminal coloring
init(autoreset=True)

# --- Utility: Clean up the input text ---
def sanitize_prompt(prompt):
    """
    Normalizes a prompt by removing punctuation and making it lowercase.
    """
    return re.sub(r'[^\w\s]', '', prompt).strip().lower()

# --- Check if a prompt is currently blocked by custom rules ---
def is_custom_prompt_blocked(prompt):
    try:
        with open("data/custom_prompt_blocks.json") as f:
            custom_blocks = json.load(f)
    except FileNotFoundError:
        return False

    now = datetime.now()
    cleaned_prompt = sanitize_prompt(prompt)

    for rule in custom_blocks:
        rule_prompt = sanitize_prompt(rule["text"])
        if cleaned_prompt == rule_prompt:
            start = datetime.fromisoformat(rule["start"])
            end = datetime.fromisoformat(rule["end"])
            if start <= now <= end:
                return True

    return False

# --- Terminal Interaction ---
if __name__ == "__main__":
    print(Style.BRIGHT + Fore.CYAN + "\n📦 PromptShield - Custom Prompt Blocker System\n")
    print(Fore.YELLOW + "Press 1 to classify a new prompt.")
    print("Press 2 to add a custom prompt block.")
    print("Type 'exit' to quit.\n")

    while True:
        choice = input(Fore.YELLOW + "Enter your choice (1 or 2): ").strip()

        if choice == "1":
            print(Style.BRIGHT + Fore.YELLOW + "\n" + "─" * 50)
            prompt = input(Fore.YELLOW + "📝 Enter a prompt\n→ ").strip()

            if is_custom_prompt_blocked(prompt):
                print(Fore.RED + "\n🚫 This prompt is currently blocked by a custom rule.")
            else:
                print(Fore.GREEN + "\n✅ Prompt is allowed. No blocks in effect.")

        elif choice == "2":
            print(Style.BRIGHT + Fore.YELLOW + "\n" + "─" * 50)
            print(Fore.MAGENTA + "🖊️  ADDING A CUSTOM PROMPT BLOCK")

            raw_prompt = input(Fore.YELLOW + "📝 Enter the exact prompt to block: ").strip()
            cleaned_prompt = sanitize_prompt(raw_prompt)

            start_time = input(Fore.YELLOW + "📅 Enter start datetime (e.g., 2025-08-04 : 22-00-00): ").strip()
            end_time = input(Fore.YELLOW + "📅 Enter end datetime   (e.g., 2025-08-04 : 23-00-00): ").strip()

            try:
                start_dt = datetime.strptime(start_time, "%Y-%m-%d : %H-%M-%S")
                end_dt = datetime.strptime(end_time, "%Y-%m-%d : %H-%M-%S")

                new_block = {
                    "text": cleaned_prompt,
                    "start": start_dt.isoformat(),
                    "end": end_dt.isoformat()
                }

                os.makedirs("data", exist_ok=True)
                if not os.path.exists("data/custom_prompt_blocks.json"):
                    with open("data/custom_prompt_blocks.json", "w") as f:
                        json.dump([], f)

                with open("data/custom_prompt_blocks.json", "r+") as f:
                    data = json.load(f)
                    data.append(new_block)
                    f.seek(0)
                    json.dump(data, f, indent=4)
                    f.truncate()

                print(Fore.GREEN + f"\n✅ Block added for prompt: '{raw_prompt}'")

            except ValueError:
                print(Fore.RED + "\n❌ Invalid datetime format. Please use 'yyyy-mm-dd : HH-MM-SS'.")
            except Exception as e:
                print(Fore.RED + f"\n❌ Something went wrong: {e}")

        elif choice.lower() == "exit":
            print(Fore.CYAN + "\n👋 Exiting PromptShield. Stay safe!\n")
            break

        else:
            print(Fore.RED + "❌ Invalid choice. Please enter 1 or 2.")
