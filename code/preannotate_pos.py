"""Create a machine-preannotated CoNLL-U file for manual correction."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import stanza
from stanza.pipeline.core import DownloadMethod


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    input_path = RESULTS_DIR / "pos_gold_sample.csv"
    output_path = RESULTS_DIR / "pos_pred_stanza.conllu"
    model_dir = ROOT / ".stanza_resources"
    data = pd.read_csv(input_path)

    stanza.download(
        "ro",
        model_dir=str(model_dir),
        processors="tokenize,pos,lemma,depparse",
        verbose=False,
    )
    pipeline = stanza.Pipeline(
        lang="ro",
        model_dir=str(model_dir),
        processors="tokenize,pos,lemma,depparse",
        use_gpu=False,
        verbose=False,
        download_method=DownloadMethod.REUSE_RESOURCES,
    )

    blocks: list[str] = []
    for row in data.itertuples(index=False):
        document = pipeline(str(row.text))
        blocks.append(f"# sent_id = {row.sentence_id}")
        blocks.append(f"# section = {row.section}")
        blocks.append(f"# text = {row.text}")
        for sentence in document.sentences:
            for word in sentence.words:
                fields = [
                    str(word.id),
                    word.text or "_",
                    word.lemma or "_",
                    word.upos or "_",
                    word.xpos or "_",
                    word.feats or "_",
                    str(word.head) if word.head is not None else "_",
                    word.deprel or "_",
                    word.deps or "_",
                    word.misc or "_",
                ]
                blocks.append("\t".join(fields))
        blocks.append("")

    output_path.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Adnotare preliminară scrisă în: {output_path}")
    print("Verifică manual etichetele înainte de a folosi fișierul ca gold standard.")


if __name__ == "__main__":
    main()
