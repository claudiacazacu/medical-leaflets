"""BERTopic and UMAP analysis for Romanian medical-leaflet sections."""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from umap import UMAP


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "leaflets.jsonl"
RESULTS_DIR = ROOT / "persoana2_results"


def repair_mojibake(value: str) -> str:
    text = value
    markers = ("Ãƒ", "Ã„", "Ã…", "Ãˆ", "Ã¢â‚¬", "Ã‚", "ï¿½")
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


def clean_text(text: str) -> str:
    text = repair_mojibake(text)
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and re.match(r"^[1-6]\.\s*", lines[0].strip()):
        lines.pop(0)
    return " ".join(lines).strip()


def load_data() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    with DATA_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item.get("lang") != "ro" or int(item.get("section", 0)) not in range(1, 7):
                continue
            text = clean_text(str(item.get("text", "")))
            if len(text.split()) < 10:
                continue
            rows.append({"doc_id": item["doc_id"], "section": int(item["section"]), "text": text})
    frame = pd.DataFrame(rows)
    if frame.empty:
        raise RuntimeError("Nu au fost găsite texte românești pentru secțiunile 1–6.")
    return frame.reset_index(drop=True)


def main() -> None:
    data = load_data()
    documents = data["text"].tolist()

    embedding_model_name = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_model = SentenceTransformer(embedding_model_name)
    embeddings = embedding_model.encode(
        documents,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    )

    umap_model = UMAP(
        n_neighbors=15,
        n_components=5,
        min_dist=0.1,
        metric="cosine",
        random_state=42,
    )
    vectorizer = CountVectorizer(ngram_range=(1, 2), min_df=5, max_df=0.95)
    topic_model = BERTopic(
        embedding_model=None,
        umap_model=umap_model,
        vectorizer_model=vectorizer,
        min_topic_size=30,
        nr_topics=12,
        calculate_probabilities=False,
        verbose=True,
    )
    topics, _ = topic_model.fit_transform(documents, embeddings)

    topic_rows: list[dict[str, object]] = []
    for topic_id in sorted(set(topics)):
        if topic_id == -1:
            topic_rows.append({"topic": -1, "count": int(sum(topic == -1 for topic in topics)), "terms": "outlier"})
            continue
        words = topic_model.get_topic(topic_id) or []
        topic_rows.append(
            {
                "topic": topic_id,
                "count": int(sum(topic == topic_id for topic in topics)),
                "terms": ", ".join(word for word, _ in words[:15]),
            }
        )

    assignments = data[["doc_id", "section"]].copy()
    assignments["topic"] = topics
    assignments.to_csv(RESULTS_DIR / "bertopic_assignments.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(topic_rows).to_csv(RESULTS_DIR / "bertopic_topics.csv", index=False, encoding="utf-8-sig")
    pd.crosstab(assignments["topic"], assignments["section"]).to_csv(
        RESULTS_DIR / "bertopic_section_crosstab.csv", encoding="utf-8-sig"
    )

    reduced = UMAP(n_neighbors=15, n_components=2, min_dist=0.1, metric="cosine", random_state=42).fit_transform(embeddings)
    plt.figure(figsize=(11, 8))
    scatter = plt.scatter(reduced[:, 0], reduced[:, 1], c=assignments["topic"], s=7, alpha=0.55, cmap="tab20")
    plt.colorbar(scatter, label="BERTopic topic")
    plt.title("UMAP projection of Romanian medical-leaflet embeddings")
    plt.xlabel("UMAP-1")
    plt.ylabel("UMAP-2")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "bertopic_umap.png", dpi=180)
    plt.close()

    metadata = {
        "documents": len(documents),
        "embedding_model": embedding_model_name,
        "umap_neighbors": 15,
        "umap_min_dist": 0.1,
        "topics_including_outlier": len(set(topics)),
        "outlier_documents": int(sum(topic == -1 for topic in topics)),
    }
    (RESULTS_DIR / "bertopic_umap_metrics.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))
    print(pd.DataFrame(topic_rows).to_string(index=False))


if __name__ == "__main__":
    main()
