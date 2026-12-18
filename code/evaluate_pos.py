"""Evaluate CoNLL-U predictions against the manually verified gold file."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"

# These records are not valid single CoNLL-U sentences. They remain in the
# source gold file for auditability but are excluded from quantitative scoring.
EXCLUDED_SENTENCE_IDS = {"8", "14", "15", "16", "17", "18", "19", "21", "22", "31"}


def read_conllu(path: Path) -> dict[str, list[dict[str, str]]]:
    sentences: dict[str, list[dict[str, str]]] = {}
    current_id = ""
    current: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("# sent_id = "):
            current_id = line.removeprefix("# sent_id = ").strip()
        elif line and not line.startswith("#"):
            fields = line.split("\t")
            if fields[0].isdigit() and len(fields) >= 8:
                current.append({"id": fields[0], "upos": fields[3], "head": fields[6], "deprel": fields[7]})
        elif not line and current_id:
            sentences[current_id] = current
            current_id, current = "", []
    return sentences


def score(gold: dict[str, list[dict[str, str]]], predicted: dict[str, list[dict[str, str]]]) -> dict[str, object]:
    upos_correct = uas_correct = las_correct = total = 0
    evaluated_sentences = 0
    skipped_sentences: list[str] = []

    for sentence_id, gold_tokens in gold.items():
        if sentence_id in EXCLUDED_SENTENCE_IDS:
            continue
        pred_tokens = predicted.get(sentence_id, [])
        if len(gold_tokens) != len(pred_tokens):
            skipped_sentences.append(sentence_id)
            continue
        if any(g["id"] != p["id"] for g, p in zip(gold_tokens, pred_tokens)):
            skipped_sentences.append(sentence_id)
            continue

        evaluated_sentences += 1
        for gold_token, pred_token in zip(gold_tokens, pred_tokens):
            total += 1
            upos_correct += gold_token["upos"] == pred_token["upos"]
            uas_correct += gold_token["head"] == pred_token["head"]
            las_correct += (
                gold_token["head"] == pred_token["head"]
                and gold_token["deprel"].lower() == pred_token["deprel"].lower()
            )

    if not total:
        return {
            "UPOS_accuracy": None,
            "UAS": None,
            "LAS": None,
            "evaluated_sentences": 0,
            "evaluated_tokens": 0,
            "skipped_sentences": ",".join(skipped_sentences),
        }
    return {
        "UPOS_accuracy": upos_correct / total,
        "UAS": uas_correct / total,
        "LAS": las_correct / total,
        "evaluated_sentences": evaluated_sentences,
        "evaluated_tokens": total,
        "skipped_sentences": ",".join(skipped_sentences),
    }


def main() -> None:
    gold_path = RESULTS_DIR / "pos_gold.conllu"
    if not gold_path.exists():
        raise FileNotFoundError("Creează mai întâi persoana2_results/pos_gold.conllu.")
    gold = read_conllu(gold_path)
    rows: list[dict[str, object]] = []
    for prediction_path in sorted(RESULTS_DIR.glob("pos_pred_*.conllu")):
        rows.append({"tool": prediction_path.stem.removeprefix("pos_pred_"), **score(gold, read_conllu(prediction_path))})
    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_DIR / "pos_metrics.csv", index=False)
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
