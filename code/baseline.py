"""Baseline classification for the Romanian medical-leaflet corpus.

The split is performed by document (not by section) to prevent leakage between
the six sections belonging to the same leaflet.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_validate
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "leaflets.jsonl"
RESULTS_DIR = ROOT / "persoana2_results"


def repair_mojibake(value: str) -> str:
    """Repair common UTF-8-as-Windows-1252 decoding errors, if present."""
    text = value
    # Do not include plain "â": it is a valid Romanian letter.
    markers = ("Ã", "Ä", "Å", "È", "â€", "Â", "�")
    for _ in range(2):
        if not any(marker in text for marker in markers):
            break
        try:
            candidate = text.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
        if candidate == text:
            break
        text = candidate
    return text


def remove_section_heading(text: str) -> str:
    """Remove the numbered heading, which would otherwise reveal the label."""
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and re.match(r"^[1-6]\.\s*", lines[0].strip()):
        lines.pop(0)
    while lines and not lines[0].strip():
        lines.pop(0)
    return "\n".join(lines).strip()


def load_data() -> pd.DataFrame:
    records: list[dict[str, object]] = []
    with DATA_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item.get("lang") != "ro" or int(item.get("section", 0)) not in range(1, 7):
                continue
            text = remove_section_heading(repair_mojibake(str(item.get("text", ""))))
            if len(text.split()) < 10:
                continue
            records.append(
                {
                    "doc_id": item["doc_id"],
                    "section": int(item["section"]),
                    "text": text,
                }
            )
    frame = pd.DataFrame(records)
    if frame.empty:
        raise RuntimeError("Nu au fost găsite exemple RO pentru secțiunile 1–6.")
    return frame


def main() -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    data = load_data()
    data.to_csv(RESULTS_DIR / "classification_dataset.csv", index=False, encoding="utf-8-sig")

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(splitter.split(data["text"], data["section"], groups=data["doc_id"]))
    train = data.iloc[train_idx]
    test = data.iloc[test_idx]

    models = {
        "naive_bayes": MultinomialNB(),
        "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "linear_svm": LinearSVC(class_weight="balanced"),
    }
    results: list[dict[str, object]] = []
    cv_results: list[dict[str, object]] = []
    labels = sorted(data["section"].unique())

    for name, estimator in models.items():
        pipeline = Pipeline(
            [
                ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
                ("model", estimator),
            ]
        )
        pipeline.fit(train["text"], train["section"])
        predictions = pipeline.predict(test["text"])
        results.append(
            {
                "model": name,
                "accuracy": accuracy_score(test["section"], predictions),
                "macro_f1": f1_score(test["section"], predictions, average="macro"),
            }
        )
        cv = cross_validate(
            pipeline,
            data["text"],
            data["section"],
            groups=data["doc_id"],
            cv=GroupKFold(n_splits=5),
            scoring={"accuracy": "accuracy", "macro_f1": "f1_macro"},
            n_jobs=-1,
        )
        cv_results.append(
            {
                "model": name,
                "cv_accuracy_mean": cv["test_accuracy"].mean(),
                "cv_accuracy_std": cv["test_accuracy"].std(),
                "cv_macro_f1_mean": cv["test_macro_f1"].mean(),
                "cv_macro_f1_std": cv["test_macro_f1"].std(),
            }
        )
        report = classification_report(test["section"], predictions, labels=labels, zero_division=0)
        (RESULTS_DIR / f"{name}_classification_report.txt").write_text(report, encoding="utf-8")
        matrix = confusion_matrix(test["section"], predictions, labels=labels)
        plt.figure(figsize=(7, 6))
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels)
        plt.xlabel("Predicție")
        plt.ylabel("Etichetă reală")
        plt.title(f"Matricea de confuzie – {name}")
        plt.tight_layout()
        plt.savefig(RESULTS_DIR / f"{name}_confusion_matrix.png", dpi=180)
        plt.close()

    pd.DataFrame(results).to_csv(RESULTS_DIR / "classification_metrics.csv", index=False)
    pd.DataFrame(cv_results).to_csv(RESULTS_DIR / "classification_cross_validation.csv", index=False)
    print(f"Exemple: {len(data)} | train: {len(train)} | test: {len(test)}")
    print(pd.DataFrame(results).to_string(index=False))
    print("\n5-fold GroupKFold:")
    print(pd.DataFrame(cv_results).to_string(index=False))


if __name__ == "__main__":
    main()
