# P1 - date (prospecte EMA)

Am strans si pregatit prospectele de la EMA, in romana si engleza, si am facut analiza exploratorie (EDA).

## Notebook-uri (in ordine)

1. `01_selectie_ema.ipynb` - alege medicamentele din tabelul EMA (uman, autorizat, fara generice si biosimilare)
2. `02_scraping_ema.ipynb` - descarca PDF-urile in romana si engleza
3. `03_extragere_prospecte.ipynb` - scoate textul din PDF si pastreaza doar prospectul
4. `04_sectiuni.ipynb` - curata textul si imparte prospectul pe sectiuni
5. `05_eda.ipynb` - verifica datele, scoate prospectele cu probleme si face analiza: lungimi, propozitii, TTR, cuvinte rare, metadate, Poisson, sablon, translationese

## Numere

- 2765 medicamente in tabelul EMA (descarcat pe 02.12.2026)
- 1569 pentru uz uman si autorizate
- 1166 fara generice si biosimilare
- 1165 dupa ce am scos Vantobra (nu mai e autorizat)
- 2330 prospecte (fiecare medicament in romana si engleza)
- 1155 medicamente (2310 prospecte) dupa ce am scos 10 cu probleme de extragere
- aproximativ 3 milioane de cuvinte in fiecare limba

## Fisiere

- `ema_final.csv` - lista cu medicamentele folosite
- `statistici_extragere.csv` - ce s-a gasit in fiecare PDF
- `statistici_sectiuni.csv` - ce sectiuni s-au gasit in fiecare prospect
- `exclus_eda.csv` - cele 10 medicamente scoase din analiza (vezi mai jos)

## Date mari

PDF-urile, textele, `leaflets.jsonl` si graficele din EDA sunt in Drive: [folderul din Drive](https://drive.google.com/drive/folders/1lv6a7tEQiEbAlNSnvdkINWME3lWsC53A?usp=share_link)

`leaflets.jsonl` are cate un rand pentru fiecare sectiune din fiecare prospect.
Sectiunea 0 e inceputul prospectului, 1-6 sunt sectiunile normale.

Ca sa lucram toti pe aceleasi date, scoateti medicamentele din `exclus_eda.csv`:

    import pandas as pd
    df = pd.read_json("leaflets.jsonl", lines=True)
    exclus = pd.read_csv("exclus_eda.csv")["doc_id"]
    df = df[~df["doc_id"].isin(exclus)]

## Probleme

- la 3 medicamente linkul PDF era diferit, le-am descarcat manual
- la 21 de prospecte (aproape toate in romana) impartirea pe sectiuni lua titlurile din cuprins si tot textul ajungea in sectiunea 6; am reparat in `04_sectiuni.ipynb`
- 10 medicamente au fost scoase din analiza: la 9 lungimea textului in romana era foarte diferita de cea in engleza (extragere taiata sau text in plus), iar Luminity avea un prospect de doar ~90 de cuvinte
- la cateva prospecte lipseste cel putin o sectiune (cel mai des sectiunea 2)
- la cateva prospecte a ramas lista cu reprezentantele din fiecare tara
