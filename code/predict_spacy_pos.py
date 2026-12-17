"""Generate spaCy Romanian PoS and dependency predictions in CoNLL-U."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import spacy


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    data = pd.read_csv(RESULTS_DIR / "pos_gold_sample.csv")
    nlp = spacy.load("ro_core_news_sm")
    blocks: list[str] = []
    for row in data.itertuples(index=False):
        document = nlp(str(row.text))
        blocks.extend([f"# sent_id = {row.sentence_id}", f"# section = {row.section}", f"# text = {row.text}"])
        for token in document:
            head = 0 if token.head == token else token.head.i + 1
            blocks.append(
                "\t".join(
                    [
                        str(token.i + 1), token.text, token.lemma_ or "_", token.pos_ or "_",
                        token.tag_ or "_", str(token.morph) or "_", str(head), token.dep_ or "_", "_", "_",
                    ]
                )
            )
        blocks.append("")
    output = RESULTS_DIR / "pos_pred_spacy.conllu"
    output.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Scris: {output}")


if __name__ == "__main__":
    main()
