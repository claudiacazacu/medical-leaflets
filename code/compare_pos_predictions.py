"""Find token-level disagreements among PoS/dependency predictions."""

from __future__ import annotations

import csv
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "persoana2_results"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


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
                current.append({"id": fields[0], "form": fields[1], "upos": fields[3], "head": fields[6], "deprel": fields[7]})
        elif not line and current_id:
            sentences[current_id] = current
            current_id, current = "", []
    return sentences


def main() -> None:
    paths = {
        "stanza": RESULTS_DIR / "pos_pred_stanza.conllu",
        "spacy": RESULTS_DIR / "pos_pred_spacy.conllu",
        "udpipe": RESULTS_DIR / "pos_pred_udpipe.conllu",
    }
    predictions = {name: read_conllu(path) for name, path in paths.items()}
    sentence_ids = sorted(set.intersection(*(set(value) for value in predictions.values())), key=int)
    rows: list[dict[str, str]] = []
    for sentence_id in sentence_ids:
        by_tool = {name: {token["id"]: token for token in data[sentence_id]} for name, data in predictions.items()}
        token_ids = sorted(set.intersection(*(set(tokens) for tokens in by_tool.values())), key=int)
        for token_id in token_ids:
            tokens = {name: by_tool[name][token_id] for name in by_tool}
            upos_values = {token["upos"] for token in tokens.values()}
            syntax_values = {(token["head"], token["deprel"]) for token in tokens.values()}
            if len(upos_values) > 1 or len(syntax_values) > 1:
                rows.append(
                    {
                        "sentence_id": sentence_id,
                        "token_id": token_id,
                        "form": next(iter(tokens.values()))["form"],
                        "stanza_upos": tokens["stanza"]["upos"],
                        "spacy_upos": tokens["spacy"]["upos"],
                        "udpipe_upos": tokens["udpipe"]["upos"],
                        "stanza_syntax": f"{tokens['stanza']['head']}:{tokens['stanza']['deprel']}",
                        "spacy_syntax": f"{tokens['spacy']['head']}:{tokens['spacy']['deprel']}",
                        "udpipe_syntax": f"{tokens['udpipe']['head']}:{tokens['udpipe']['deprel']}",
                    }
                )
    output = RESULTS_DIR / "pos_disagreements.csv"
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["sentence_id", "token_id"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Propoziții comune: {len(sentence_ids)}")
    print(f"Tokeni cu dezacord: {len(rows)}")
    print(f"Scris: {output}")


if __name__ == "__main__":
    main()
