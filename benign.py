import os
import pandas as pd
from datasets import load_dataset

# create 'data' folder if it doesn't exist already
os.makedirs("data", exist_ok=True)

# loading the Dolly dataset (Databricks dropped this — pretty cool)
dolly = load_dataset("databricks/databricks-dolly-15k", split="train")

# just grabbing the first 1000 prompts — don’t need the whole thing
prompts = [item["instruction"] for item in dolly.select(range(1000))]

# put them into a df w/ a label (0 = safe/benign)
df = pd.DataFrame({
    "prompt": prompts,
    "label": 0
})

# save to csv (no index column, nobody wants that)
df.to_csv("data/benign.csv", index=False)

print("✔️  Done. 1000 prompts saved to data/benign.csv 🚀")
