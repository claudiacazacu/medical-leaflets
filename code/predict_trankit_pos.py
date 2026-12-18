"""Generate Trankit Romanian PoS and dependency predictions in CoNLL-U."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from trankit import Pipeline


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    data = pd.read_csv(RESULTS_DIR / "pos_gold_sample.csv")
    pipeline = Pipeline(lang="romanian", cache_dir=str(ROOT / ".trankit_cache"), gpu=False)
    blocks: list[str] = []
    for row in data.itertuples(index=False):
        result = pipeline.posdep(str(row.text))
        blocks.extend([f"# sent_id = {row.sentence_id}", f"# section = {row.section}", f"# text = {row.text}"])
        for sentence in result.get("sentences", []):
            for token in sentence.get("tokens", []):
                blocks.append(
                    "\t".join(
                        [
                            str(token.get("id", "_")), token.get("text", "_"), token.get("lemma", "_") or "_",
                            token.get("upos", "_") or "_", token.get("xpos", "_") or "_",
                            token.get("feats", "_") or "_", str(token.get("head", "_")),
                            token.get("deprel", "_") or "_", token.get("deps", "_") or "_",
                            token.get("misc", "_") or "_",
                        ]
                    )
                )
        blocks.append("")
    output = RESULTS_DIR / "pos_pred_trankit.conllu"
    output.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Scris: {output}")


if __name__ == "__main__":
    main()
