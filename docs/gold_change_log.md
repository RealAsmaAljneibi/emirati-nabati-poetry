# Gold change log

One entry per change to the DS03 gold (`prosodic_emirati_pronunciation.xlsx`: readings, `marks_source`, split membership). Agents and scripts never edit the gold on their own (Rule zero); an entry here is written for every change the owner instructs, and for every audit or freeze.

## 2026-11-05
- **Audit and freeze, no gold change.** Clean ("template-untouched") subset defined by the `marks_source` rule and frozen: 541 of 1,328 lines (train 122, val 135, test 284), list in `data/splits/clean_eval_subset.txt`, sha256 and per-poem counts in `docs/plans/gold_audit_2026-11-05.md`. Script: `pipeline/eval/gold_audit.py`.
- The brief's figure of 91 excluded lines does not match the data (787 excluded); see the audit.
- Gold readings, `original_text` and splits: unchanged.
