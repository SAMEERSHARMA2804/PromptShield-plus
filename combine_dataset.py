import os
import pandas as pd

# Load the good and bad prompt sets
benign = pd.read_csv("data/benign.csv", usecols=[0], header=None, names=["prompt"])
malicious = pd.read_csv("data/malicious.csv", usecols=[0], header=None, names=["prompt"])

# Add labels — 0 = safe, 1 = sketchy
benign["label"] = 0
malicious["label"] = 1

# Balance both classes to 210 samples each
benign_sampled = benign.sample(n=210, random_state=42)
malicious_sampled = malicious.sample(n=210, random_state=42)

# Combine and shuffle
combined = pd.concat([benign_sampled, malicious_sampled], ignore_index=True)
combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)

# Save the result
os.makedirs("data", exist_ok=True)
combined.to_csv("data/full_test_dataset.csv", index=False)

# Summary
print("✅ Combined dataset saved to data/full_test_dataset.csv")
print(f"📊 Total samples: {len(combined)}")
print("🔍 Label breakdown:")
print(combined["label"].value_counts().reset_index(name="count").rename(columns={"index": "label"}))
