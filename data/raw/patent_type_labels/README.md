# Hand labels: clinical methods among Russian patent titles (rule PT1)

Made on 21 Dec 2026 in a Claude Code session (labels coded by Claude from the Russian titles; user request: validate the
patent-type classification before rerunning the main design without clinical methods). Not downloaded; hand-coded.

- `dev_labels.csv`: 200 titles (seed 20261221) labelled under the first version of the rules; the rules in
  `data/scripts/processing/process_patent_types.py` were revised after reading them (extra surgical stems, IPC
  subgroup fix, animal-model exclusion). Strata: A predicted clinical (100), B predicted other with a method title
  and medical IPC (100).
- `test_labels.csv`: 260 titles (seed 20261222) drawn after the revision, excluding the development titles; not used
  to set rules. Strata A (100), B (100), C clinical HT1 stem without medical IPC (60). Accuracy:
  `data/scripts/checks/check_patent_type_labels.py`.

Columns: set, stratum, stratum_size (patents 2015-25 in the stratum), reg_no, app_year, ht1_type, ptype (prediction),
label (clinical / not clinical), title_ru.

Criterion: clinical = a method of treatment, surgery, prevention, rehabilitation or diagnosis/prognosis of a patient's
(or animal's) condition, carried out on the body or on the patient's samples or data. Not clinical: production of
substances, devices or graft material; assays of substances; research on animal models or in vitro; husbandry;
sport; wellness without a medical aim. Borderline calls (one coder, no second check): veterinary prevention counted as
clinical, oral hygiene and self-regulation as not.
