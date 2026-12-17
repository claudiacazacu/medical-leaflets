"""Generate UDPipe Romanian PoS and dependency predictions in CoNLL-U."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from ufal.udpipe import Model, Pipeline, ProcessingError


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"
MODEL_PATH = ROOT / "models" / "romanian-rrt-ud-2.5-191206.udpipe"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    data = pd.read_csv(RESULTS_DIR / "pos_gold_sample.csv")
    model = Model.load(str(MODEL_PATH))
    if model is None:
        raise RuntimeError(f"Modelul UDPipe nu a putut fi încărcat: {MODEL_PATH}")
    pipeline = Pipeline(model, "horizontal", Pipeline.DEFAULT, Pipeline.DEFAULT, "conllu")
    blocks: list[str] = []
    for row in data.itertuples(index=False):
        error = ProcessingError()
        result = pipeline.process(str(row.text), error)
        if error.occurred():
            raise RuntimeError(error.message)
        blocks.extend([f"# sent_id = {row.sentence_id}", f"# section = {row.section}", f"# text = {row.text}"])
        blocks.extend(line for line in result.strip().splitlines() if line and not line.startswith("#"))
        blocks.append("")
    output = RESULTS_DIR / "pos_pred_udpipe.conllu"
    output.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Scris: {output}")


if __name__ == "__main__":
    main()
