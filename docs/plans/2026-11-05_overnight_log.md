# Overnight log, 5 Nov 2026

Unattended run. Hard rules from the brief are followed; conservative option taken at every decision.

## Environment (start)
- macOS, no GPU (no `nvidia-smi`), `.venv` had only openpyxl; no sklearn, torch, transformers or peft. Only API key in the environment: a search key (no LLM key).

## T1 gold audit: done
- Rule, per-poem counts and the frozen subset: `docs/plans/gold_audit_2026-11-05.md`. 541 of 1,328 clean (train 122 / val 135 / test 284).
- **Finding:** the brief says 91 excluded lines; the data gives 787. 91 = 632 − 541, a mix of two different bases. Reported as is.
- `data/splits/` is git-ignored with the rest of `data/`; the sha256 of the list is in the audit so the freeze is checkable.
