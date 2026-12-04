# P1 - date (prospecte EMA)

Am strans si pregatit prospectele de la EMA, in romana si engleza.

## Notebook-uri (in ordine)

1. `01_selectie_ema.ipynb` - alege medicamentele din tabelul EMA (uman, autorizat, fara generice si biosimilare)
2. `02_scraping_ema.ipynb` - descarca PDF-urile in romana si engleza
3. `03_extragere_prospecte.ipynb` - scoate textul din PDF si pastreaza doar prospectul
4. `04_sectiuni.ipynb` - curata textul si imparte prospectul pe sectiuni

## Numere

- 2765 medicamente in tabelul EMA (descarcat pe 02.12.2026)
- 1569 pentru uz uman si autorizate
- 1166 fara generice si biosimilare
- 1165 dupa ce am scos Vantobra (nu mai e autorizat)
- 2330 prospecte (fiecare medicament in romana si engleza)
- la 98% din prospecte s-au gasit toate cele 6 sectiuni

## Fisiere

- `ema_final.csv` - lista cu medicamentele folosite
- `statistici_extragere.csv` - ce s-a gasit in fiecare PDF
- `statistici_sectiuni.csv` - ce sectiuni s-au gasit in fiecare prospect

## Date mari

PDF-urile, textele si `leaflets.jsonl` sunt in Drive: [folderul din Drive](https://drive.google.com/drive/folders/1lv6a7tEQiEbAlNSnvdkINWME3lWsC53A?usp=share_link)

`leaflets.jsonl` are cate un rand pentru fiecare sectiune din fiecare prospect.
Sectiunea 0 e inceputul prospectului, 1-6 sunt sectiunile normale.

## Probleme 

- la 3 medicamente linkul PDF era diferit, le-am descarcat manual
- la aproximativ 2% din prospecte lipseste cel putin o sectiune
- la aproximativ 2% din prospecte a ramas lista cu reprezentantele din fiecare tara