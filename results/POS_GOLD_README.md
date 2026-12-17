# Gold standard PoS și parsing

Fișierul `pos_gold_sample.csv` conține 60 de propoziții, câte 10 din fiecare
secțiune. Pentru fiecare propoziție trebuie adnotate manual tokenii în format
CoNLL-U: ID, FORM, LEMMA, UPOS, XPOS, FEATS, HEAD, DEPREL, DEPS, MISC.

Porniți de la `pos_gold_template.conllu` și salvați rezultatul în
`pos_gold.conllu`. Nu folosiți etichetele produse automat
de modelele evaluate drept gold standard; ele pot fi folosite doar ca sugestii
în timpul verificării manuale.
