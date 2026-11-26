# Results before the ISIC -> NACE correction (rule M4, 26 Nov 2026)

Complete copy of `empirics/results/figures/`, `empirics/results/tables/` and `reports/` as committed at git tag
`pre-isic-nace-fix` (commit fd44076), i.e. before the first-3-digits ISIC -> NACE rule was replaced by the official
UNSD correspondence. Files are byte-identical to that commit (git stores them only once).

- Rule and reason: ANALYSIS_PLAN.md, decision M4; `data/scripts/cleaning/clean_isic4_nace2.py`.
- Processed data of that state: `data/backup_pre_isic_nace_fix/` (local only; data is not in git).
- Full rollback of code and results: `git checkout pre-isic-nace-fix` (or reset the branch to the tag).
