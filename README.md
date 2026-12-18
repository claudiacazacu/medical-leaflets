# Medical Leaflets: Are They Really Simple?

Package leaflets are written for patients, but are they actually easy to understand? This project studies the language of the medical leaflets published by the European Medicines Agency (EMA), in Romanian and English.

Course project for *Archaeology of Intelligent Machines*, Faculty of Mathematics and Computer Science, University of Bucharest, 2026.

**Team:** Claudia Cazacu, Melysa Sali, Mario Neica

## Project status

| Part | Status |
|---|---|
| Corpus collection and cleaning | done |
| Exploratory data analysis | done |
| Discriminative words (Poisson) | done |
| Translationese analysis | first results |
| Topic modelling, clustering and section classification | done (Romanian BERT: pilot only) |
| PoS tagging and dependency parsing evaluation | done (spaCy, Stanza; UDPipe not scored) |
| Complexity analysis with language models | done (60-sentence sample) |
| Mid-term report | done |

## Repository structure

```
p1_date/          data collection, cleaning and exploratory analysis (Claudia)
code/             topic modelling, classification and PoS evaluation scripts (Mario)
results/          outputs of the scripts in code/ (Mario)
p3_complexitate/  sentence complexity, surprisal and spelling errors (Melysa)
raport/           project report (LaTeX, ACL template) and compiled PDF
```

### `p1_date/`

The notebooks follow the order of the pipeline:

| Notebook | What it does |
|---|---|
| `01_selectie_ema.ipynb` | selects the medicines from the EMA table |
| `02_scraping_ema.ipynb` | downloads the Romanian and English PDFs |
| `03_extragere_prospecte.ipynb` | extracts the text and keeps only the package leaflet |
| `04_sectiuni.ipynb` | cleans the text and splits each leaflet into sections |
| `05_eda.ipynb` | checks the data and runs the exploratory, Poisson and translationese analyses |

The same folder also contains:

| File | Content |
|---|---|
| `ema_final.csv` | the 1165 selected medicines and their metadata |
| `statistici_extragere.csv` | extraction results for each PDF |
| `statistici_sectiuni.csv` | sections found in each leaflet |
| `exclus_eda.csv` | the 10 medicines excluded from the analysis |

### `code/` and `results/`

| Script | What it does |
|---|---|
| `baseline.py` | prepares the Romanian section texts (sections 1-6, at least 10 words, headings removed) and runs the section classifiers (Naive Bayes, Logistic Regression, Linear SVM) |
| `topics.py` | LDA topics and TF-IDF + K-Means clustering |
| `bertopic_umap.py` | BERTopic topics with multilingual sentence embeddings and UMAP |
| `preannotate_pos.py` | pre-annotates the 60 gold sentences with Stanza, as a starting point for manual correction |
| `predict_spacy_pos.py`, `predict_udpipe_pos.py`, `predict_trankit_pos.py` | PoS tags and dependency trees from each tool (Trankit could not be run with Python 3.12) |
| `evaluate_pos.py`, `compare_pos_predictions.py` | UPOS, UAS and LAS against the gold standard, and the disagreements between tools |

The scripts were run locally: they read `leaflets.jsonl` from their own folder and write to `persoana2_results/`. The files they produced were then copied to `results/`, for example `classification_metrics.csv`, `lda_topics.csv`, `bertopic_topics.csv`, `pos_metrics.csv` and the confusion matrices. The manually corrected gold standard is `results/pos_gold.conllu` (see `results/POS_GOLD_README.md`).

### `p3_complexitate/`

| File | What it does |
|---|---|
| `01_selectie_propozitii.ipynb` | selects 60 Romanian sentences, 10 from each section, and creates one annotation file per person (`adnotare_1-3.xlsx`) |
| `02_surprisal.ipynb` | surprisal of each word with RoGPT2-medium, GPT-Neo 1.3B and Qwen2.5-1.5B |
| `03_cuvinte.ipynb` | complex words (unknown to Hunspell and rare in wordfreq) and possible spelling errors in all Romanian leaflets |
| `04_comparatie.ipynb` | compares surprisal, ChatGPT grades and readability indices with the human grades |
| `05_readerbench.py` | five ReaderBench indices for the 60 sentences |

The main outputs are `masuri_propozitii.csv` (all measures for each sentence), `corelatii_umane.csv` and `corelatii_chatgpt.csv` (Spearman correlations), `cuvinte_complexe.csv` and `greseli_candidate.csv`. The ChatGPT prompt is in `prompt_chatgpt.txt`.

## Dataset

The source is the EMA medicines table, downloaded on 2 December 2026.

| Filtering step | Medicines |
|---|---:|
| EMA table | 2765 |
| Human use, authorised | 1569 |
| No generics or biosimilars | 1166 |
| Vantobra removed (no longer authorised) | 1165 |
| Extraction problems removed | **1155** |

The final corpus has **2310 leaflets** (one Romanian and one English version for each medicine) and about 3 million words per language. All six standard sections were found in 98.4% of the leaflets.

The PDFs, texts and `.jsonl` files are too large for GitHub and are stored in [Google Drive](https://drive.google.com/drive/folders/1lv6a7tEQiEbAlNSnvdkINWME3lWsC53A?usp=share_link):

- `leaflets_curat.jsonl`: the final corpus (1155 medicines, 16121 rows), used for the analyses
- `leaflets.jsonl`: the corpus before the last filtering step (1165 medicines), used as input for `05_eda.ipynb`

Each row is one section of one leaflet:

| Field | Meaning |
|---|---|
| `doc_id`, `drug` | medicine identifier and name |
| `source` | data source (`EMA`) |
| `lang` | `ro` or `eng` |
| `section` | 0 = text before the first section, 1-6 = standard sections |
| `text` | section text |
| `active_substance`, `atc1`, `atc2`, `therapeutic_area`, `holder` | medicine metadata |

```python
import pandas as pd
df = pd.read_json("leaflets_curat.jsonl", lines=True)
```

## Results

- **Length:** leaflets have on average about 2610 words in English and 2730 in Romanian. Section 2 (what to know before taking the medicine) is the longest, followed by Section 4 (possible side effects).
- **Discriminative words:** a Poisson model separates Sections 2 and 4 with an accuracy of 1.0 using all words. With only the 20 most discriminative words, accuracy is 0.976 for Romanian and 1.0 for English. The task is easy, partly because EMA leaflets use standard headings and fixed phrases.
- **Translationese:** second-person forms of address are about 38 times more frequent in the Romanian leaflets than in general Romanian, compared to about 3.5 times in English. This may suggest an influence of English on the Romanian versions, but polite forms of address may also play a role.
- **Topics:** LDA finds topics such as dosage, tablets, expiry and disposal, and adverse reactions. K-Means clusters follow the leaflet sections but are weakly separated (silhouette 0.07). BERTopic finds more specific topics, such as insulin and diabetes, nuclear medicine and eye-related reactions.
- **Section classification:** with TF-IDF features and five-fold grouped cross-validation, Linear SVM reaches a mean accuracy of 0.9954, Logistic Regression 0.9938 and Naive Bayes 0.9823. A Romanian BERT pilot (frozen encoder, 360 texts, one epoch) reached 0.62 and is not directly comparable.
- **PoS tagging and parsing:** on 60 gold sentences, Stanza scores 1.000 UPOS, 1.000 UAS and 0.999 LAS, and spaCy 0.951, 0.919 and 0.884. UDPipe was not scored because its tokenisation did not match the gold standard.
- **Sentence complexity:** the three of us graded 60 sentences from 1 to 5 (Krippendorff's alpha 0.64). ChatGPT's grades are the closest to ours (Spearman 0.81), and the share of rare words is the best simple measure (0.58). Surprisal alone correlates weakly (0.15-0.30), and better once sentence length is controlled (0.46-0.55). Sections 1 and 6 were graded hardest and storage instructions easiest.
- **Spelling errors and complex words:** 612 possible spelling errors appear in 440 of the 1155 leaflets (38%); 97.9% of a manually checked sample were real errors. 4224 complex words were found, most often in Sections 6, 1 and 2.

## Running the analysis

The notebooks were written for Google Colab, with the data in Google Drive. The collected corpus is already available, so the analysis can be reproduced without downloading the PDFs again:

1. Copy `leaflets.jsonl` to a folder named `arheologie` in your Google Drive.
2. Open `05_eda.ipynb` in Colab.
3. Run all cells. `wordfreq` is installed by the notebook.

The complexity notebooks in `p3_complexitate/` were also run in Colab and use the same `leaflets.jsonl`. The scripts in `code/` need `leaflets.jsonl` in the `code/` folder.

Main tools: Python, pandas, PyMuPDF, scikit-learn, wordfreq, matplotlib, seaborn, BERTopic, spaCy, Stanza, UDPipe, Hugging Face Transformers, Hunspell and ReaderBench.

## Known limitations

- The corpus has no leaflets originally written in Romanian, so translation effects cannot be separated from other features of the language.
- 38 of the 2310 leaflets are missing at least one section.
- The list of local representatives could not be removed from a few leaflets.
- 10 medicines were excluded: in 9 cases the Romanian and English texts had very different lengths, and Luminity had a leaflet of only about 90 words.
- The topic and classification experiments report 1163 Romanian leaflets, while the final corpus has 1155 medicines; this difference still has to be checked.
- The Poisson and section classification tasks are easy, because EMA leaflets share fixed phrases and headings.
- The PoS evaluation and the complexity analysis use only 60 sentences, and the complexity grades come from three students rather than patients.
- The Romanian BERT result is a pilot, and Trankit could not be evaluated.
