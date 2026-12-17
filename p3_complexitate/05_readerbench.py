import sys
from unittest.mock import MagicMock

import pandas as pd

sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else "rbpy-rb-0.12.4")
# ReaderBench le importa pentru modelele semantice, pe care nu le folosim aici
for modul in ("tensorflow", "tensorflow.keras", "transformers"):
    sys.modules[modul] = MagicMock()

from rb.core.lang import Lang
from rb.core.document import Document
from rb.core.pos import POS
from rb.core.text_element_type import TextElementType
from rb.complexity.index_category import IndexCategory
from rb.complexity.measure_function import MeasureFunction
from rb.complexity.morphology.pos_main import PosMain
from rb.complexity.morphology.unq_pos_main import UnqPosMain

FARA = {"WdMaxDpthHypTree", "WdAvgDpthHypTree", "NoWdPathsHypTree", "Polysemy", "NoNamedEntity"}
indici = [i for c in (IndexCategory.SURFACE, IndexCategory.SYNTAX, IndexCategory.WORD)
          for i in c.create(Lang.RO, None) if type(i).__name__ not in FARA]
for pos in (POS.NOUN, POS.VERB, POS.ADJ, POS.ADV, POS.PRON):
    indici += [k(Lang.RO, pos, TextElementType.SENT.value, MeasureFunction.AVG) for k in (PosMain, UnqPosMain)]

prop = pd.read_csv("propozitii_60.csv")
randuri = []
for r in prop.itertuples():
    doc = Document(Lang.RO, r.propozitie)
    randuri.append({"id": r.id, **{repr(i): i.process(doc) for i in indici}})
rez = pd.DataFrame(randuri).set_index("id")
rez = rez.loc[:, rez.nunique() > 1]      # scoatem indicii constanti
rez = rez.loc[:, ~rez.T.duplicated()]    # pe o singura propozitie, media si maximul sunt deseori identice
rez.round(4).to_csv("readerbench_60.csv", encoding="utf-8-sig")
print(rez.shape[1], "indici diferiti pentru", len(rez), "propozitii")
