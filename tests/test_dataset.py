from pathlib import Path

import pandas as pd


def test_training_dataset_has_binary_labels_and_prompt_text():
    path = Path(__file__).resolve().parents[1] / "full_test_dataset.csv"
    data = pd.read_csv(path)
    assert {"prompt", "label"}.issubset(data.columns)
    clean = data[["prompt", "label"]].dropna()
    labels = set(pd.to_numeric(clean["label"], errors="coerce").dropna().astype(int))
    assert labels == {0, 1}
    assert clean["prompt"].astype(str).str.strip().ne("").all()
