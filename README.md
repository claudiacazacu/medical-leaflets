# P1 - date (prospecte EMA)

Am strans si pregatit prospectele de la EMA, in romana si engleza, si am facut analiza exploratorie (EDA).

## Notebook-uri (in ordine)

1. `01_selectie_ema.ipynb` - alege medicamentele din tabelul EMA (uman, autorizat, fara generice si biosimilare)
2. `02_scraping_ema.ipynb` - descarca PDF-urile in romana si engleza
3. `03_extragere_prospecte.ipynb` - scoate textul din PDF si pastreaza doar prospectul
4. `04_sectiuni.ipynb` - curata textul si imparte prospectul pe sectiuni
5. `05_eda.ipynb` - verifica datele, scoate prospectele cu probleme si face analiza: lungimi, propozitii, TTR, cuvinte rare, metadate, Poisson, sablon, translationese; salveaza `leaflets_curat.jsonl`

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

PDF-urile, textele, fisierele `.jsonl` si graficele din EDA sunt in Drive: [folderul din Drive](https://drive.google.com/drive/folders/1lv6a7tEQiEbAlNSnvdkINWME3lWsC53A?usp=share_link)

**Pentru analize folositi `leaflets_curat.jsonl`** (1155 medicamente, 16121 randuri). Cele 10 medicamente cu probleme sunt deja scoase:

    import pandas as pd
    df = pd.read_json("leaflets_curat.jsonl", lines=True)

`leaflets.jsonl` e varianta originala, cu toate cele 1165 de medicamente. Din ea porneste `05_eda.ipynb`, care alege ce se exclude si salveaza varianta curata. Nu o stergeti si nu o modificati.

Ambele au cate un rand pentru fiecare sectiune din fiecare prospect.
Sectiunea 0 e inceputul prospectului, 1-6 sunt sectiunile normale.

## Probleme

- la 3 medicamente linkul PDF era diferit, le-am descarcat manual
- la 21 de prospecte (aproape toate in romana) impartirea pe sectiuni lua titlurile din cuprins si tot textul ajungea in sectiunea 6; am reparat in `04_sectiuni.ipynb`
- 10 medicamente au fost scoase din analiza: la 9 lungimea textului in romana era foarte diferita de cea in engleza (extragere taiata sau text in plus), iar Luminity avea un prospect de doar ~90 de cuvinte
- la 38 din cele 2310 prospecte lipseste cel putin o sectiune (cel mai des sectiunea 2); celelalte 98.4% le au pe toate 6
- la cateva prospecte a ramas lista cu reprezentantele din fiecare tara

## Raport

Raportul mid-term (LaTeX) e in folderul `raport/`.
