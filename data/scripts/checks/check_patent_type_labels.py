"""Accuracy of the clinical-method classification (rule PT1, process_patent_types.py) against hand labels.

Hand labels (data/raw/patent_type_labels/, coded by Claude on 21 Dec 2026 from the Russian titles; criterion: a method
of treatment, surgery, prevention, rehabilitation or diagnosis/prognosis of a patient's or animal's condition, carried
out on the body or on the patient's samples or data; not clinical: production, assays of substances, research on
animal models or in vitro, husbandry, sport, wellness without a medical aim):
  dev_labels.csv   200 titles, used to revise the rules (not used here)
  test_labels.csv  260 titles drawn after the revision: A predicted clinical (100), B predicted other with a method
                   title and medical IPC (100), C clinical HT1 stem without medical IPC (60)
Estimates (2015-25 domestic patents, stratum sizes from the sample file):
  precision = share clinical in A; missed = sum over B, C of share clinical x stratum size;
  recall = true clinical in A / (true clinical in A + missed). Patents outside A, B, C (product titles, non-medical
  methods without clinical stems) are assumed not clinical.
Also: the broad variant's share of true clinical among the B titles it adds.
Asserts that the current classification still gives the labelled predictions (labels refer to these rules).
Output: data/processed/patent_types/label_accuracy.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
P = ROOT / "data" / "processed" / "patent_types"


def main():
    lab = pd.read_csv(ROOT / "data" / "raw" / "patent_type_labels" / "test_labels.csv", dtype={"reg_no": str})
    cur = pd.read_parquet(P / "ru_domestic_patent_types.parquet", columns=["reg_no", "ptype", "clinical_broad"])
    m = lab.merge(cur, on="reg_no", how="left", suffixes=("_labelled", ""), validate="1:1")
    assert (m.ptype == m.ptype_labelled).all(), "classification changed since the test labels were drawn: relabel"
    m["y"] = m.label == "clinical"
    g = m.groupby("stratum").agg(n=("y", "size"), clinical=("y", "sum"), size=("stratum_size", "first"))
    g["share_clinical"] = g.clinical / g.n
    a, b, c = (g.loc[g.index.str.startswith(k)].iloc[0] for k in "ABC")
    tp = a.share_clinical * a["size"]
    missed = b.share_clinical * b["size"] + c.share_clinical * c["size"]
    se_a = (a.share_clinical * (1 - a.share_clinical) / a.n) ** 0.5
    bb = m[m.stratum.str.startswith("B")]
    rows = [("precision (share of predicted clinical that is clinical)", a.share_clinical, se_a),
            ("missed clinical patents 2015-25 (B and C)", missed, None),
            ("recall", tp / (tp + missed), None),
            ("broad variant: share clinical among B titles it adds", bb[bb.clinical_broad].y.mean(), None),
            ("broad variant: share of B clinical titles it captures", bb[bb.y].clinical_broad.mean(), None)]
    out = pd.DataFrame(rows, columns=["measure", "value", "se"])
    out.to_csv(P / "label_accuracy.csv", index=False)
    print(g.to_string())
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
