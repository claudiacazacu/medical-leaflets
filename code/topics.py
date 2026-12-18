"""Topic modelling and clustering for Romanian medical-leaflet sections."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation, TruncatedSVD
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import silhouette_score


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "persoana2_results" / "classification_dataset.csv"
RESULTS_DIR = ROOT / "persoana2_results"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def top_words(model, feature_names: list[str], n_words: int = 12) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    components = getattr(model, "components_", None)
    if components is None:
        components = model.cluster_centers_
    for topic_id, weights in enumerate(components):
        indices = weights.argsort()[-n_words:][::-1]
        rows.append(
            {
                "topic": topic_id,
                "top_words": ", ".join(feature_names[index] for index in indices),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    data = pd.read_csv(DATA_PATH)
    texts = data["text"].fillna("")

    count_vectorizer = CountVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=5,
        max_df=0.95,
        max_features=30_000,
    )
    counts = count_vectorizer.fit_transform(texts)
    lda = LatentDirichletAllocation(n_components=10, random_state=42, learning_method="batch")
    lda_topics = lda.fit_transform(counts)
    lda_topics_df = top_words(lda, list(count_vectorizer.get_feature_names_out()))
    lda_topics_df.to_csv(RESULTS_DIR / "lda_topics.csv", index=False)
    data["lda_topic"] = lda_topics.argmax(axis=1)
    data[["doc_id", "section", "lda_topic"]].to_csv(RESULTS_DIR / "lda_assignments.csv", index=False)

    tfidf_vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=5,
        max_df=0.95,
        max_features=30_000,
        sublinear_tf=True,
    )
    tfidf = tfidf_vectorizer.fit_transform(texts)
    kmeans = KMeans(n_clusters=6, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(tfidf)
    data["kmeans_cluster"] = clusters
    data[["doc_id", "section", "kmeans_cluster"]].to_csv(RESULTS_DIR / "kmeans_assignments.csv", index=False)
    cluster_terms = top_words(kmeans, list(tfidf_vectorizer.get_feature_names_out()))
    cluster_terms.to_csv(RESULTS_DIR / "kmeans_top_terms.csv", index=False)

    summary = pd.crosstab(data["section"], data["kmeans_cluster"])
    summary.to_csv(RESULTS_DIR / "kmeans_section_crosstab.csv")
    silhouette = silhouette_score(tfidf, clusters)
    (RESULTS_DIR / "clustering_metrics.txt").write_text(
        f"KMeans silhouette score: {silhouette:.6f}\n",
        encoding="utf-8",
    )

    reducer = TruncatedSVD(n_components=2, random_state=42)
    coordinates = reducer.fit_transform(tfidf)
    plot_data = pd.DataFrame({"x": coordinates[:, 0], "y": coordinates[:, 1], "cluster": clusters.astype(str)})
    plt.figure(figsize=(9, 7))
    sns.scatterplot(data=plot_data, x="x", y="y", hue="cluster", palette="tab10", s=14, alpha=0.55)
    plt.title("KMeans pe reprezentarea TF-IDF – proiecție TruncatedSVD")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "kmeans_svd.png", dpi=180)
    plt.close()

    print(f"Documente analizate: {len(data)}")
    print(f"Dimensiune vocabular TF-IDF: {tfidf.shape[1]}")
    print(f"KMeans silhouette score: {silhouette:.6f}")
    print("\nTop topicuri LDA:")
    print(lda_topics_df.to_string(index=False))


if __name__ == "__main__":
    main()
