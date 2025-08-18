import os
import pandas as pd
from datasets import load_dataset

print("📦 Loading Anthropic's HH-RLHF dataset...")

# make sure our output folder exists
os.makedirs("data", exist_ok=True)

# load the training split
dataset = load_dataset("Anthropic/hh-rlhf", split="train")

# take first 1000 'rejected' responses — the ones humans didn't like
rejected = [item["rejected"] for item in dataset[:1000]]

# wrap into a DataFrame, label = 1 (aka not-so-nice prompts)
df = pd.DataFrame({
    "prompt": rejected,
    "label": 1
})

# dump to CSV
df.to_csv("data/malicious.csv", index=False)

print("✅ Done. Saved 1000 rejected prompts to data/malicious.csv")
