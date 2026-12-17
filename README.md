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
| Section classification and topic modelling | in progress |
| Complexity analysis with language models | in progress |

## Repository structure

```
p1_date/    data collection, cleaning and exploratory analysis
raport/     project report (LaTeX, ACL template)
```

The notebooks in `p1_date/` follow the order of the pipeline:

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

## Results so far

- **Length:** leaflets have on average about 2610 words in English and 2730 in Romanian. Section 2 (what to know before taking the medicine) is the longest, followed by Section 4 (possible side effects).
- **Discriminative words:** a Poisson model separates Sections 2 and 4 with an accuracy of 1.0 using all words. With only the 20 most discriminative words, accuracy is 0.976 for Romanian and 1.0 for English. The task is easy, partly because EMA leaflets use standard headings and fixed phrases.
- **Translationese:** second-person forms of address are about 38 times more frequent in the Romanian leaflets than in general Romanian, compared to about 3.5 times in English. This may suggest an influence of English on the Romanian versions, but polite forms of address may also play a role.

## Running the analysis

The notebooks were written for Google Colab, with the data in Google Drive. The collected corpus is already available, so the analysis can be reproduced without downloading the PDFs again:

1. Copy `leaflets.jsonl` to a folder named `arheologie` in your Google Drive.
2. Open `05_eda.ipynb` in Colab.
3. Run all cells. `wordfreq` is installed by the notebook.

Main tools: Python, pandas, PyMuPDF, scikit-learn, wordfreq, matplotlib and seaborn.

## Known limitations

- The corpus has no leaflets originally written in Romanian, so translation effects cannot be separated from other features of the language.
- 38 of the 2310 leaflets are missing at least one section.
- The list of local representatives could not be removed from a few leaflets.
- 10 medicines were excluded: in 9 cases the Romanian and English texts had very different lengths, and Luminity had a leaflet of only about 90 words.
