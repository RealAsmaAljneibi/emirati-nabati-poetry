# ADR-0007: Scan with the Khalīlī string, the asbāb and awtād, and baḥr templates (no 2s and 3s)

Status: accepted (owner, 3 Nov 2026). Source: Bu Nasser's rulings of 3 Nov 2026 and his course notes (BN-NOTES-2026-11).
Supersedes the 2s/3s scanning described in the earlier guideline. (The number 0004 was already taken by the similarity ADR, so this is 0007.)

## Context
- On 30 Oct 2026 the 2s/3s scan with Pattern A/B was run on a first poem (MIT-0016): the result was Pattern A, المسحوب, 9 of 28 lines fitting.
  On all 1,328 confirmed DS03 lines it fitted 539 strictly; book meters and licences raised that to 918, but the cost was a growing list of
  allowances that no expert had ruled on.
- On 3 Nov 2026 Bu Nasser gave two hard rules (R1, R2), asked for the notes' list of asbāb and awtād, removed two labels, and said consistency
  means ṣadr with ṣadrs and ʿajuz with ʿajuz. He does not prefer the 2s and 3s.

## Decision
Scan: letter states → Khalīlī `/` `0` string (per-symbol map to L3 and L0) → R1, R2, F1 → asbāb and awtād (v3 §6) → baḥr templates (v3 §7–8).
Consistency: each line against its class reference (ṣadr, ʿajuz; mashṭūr is one class). No LLM in the engine. Rule zero: readings are read-only.

## Consequences
- The 2/3 layer, the divider rules, group exclusivity and Pattern A/B are removed from schema, outputs, docs and decision path. The old module
  was moved to `legacy/` and removed on 4 Nov 2026 (last in git at `ca0379c`). It is used at most once, to fill the "previous verdict" column of the re-scan report.
- Output schema DS03-v3 (v3 §12): no `numeric_2_3`, no `pattern`; adds `khalili`, `rule_flags`, `units`, `tafilat`, `match`, `verdict`.
- المنكوس is identified by its rhyme structure, not by a template. `bayt_form` gains mathlūth and marbūʿ.
- The midterm and final report must state the method change and cite the 3 Nov 2026 ruling. v3.1 is close to the submitted proposal's Khalīlī
  encoding and its alignment to the poem's own reference, with taf'īlāt and baḥr naming added on top.
- الردح is part of v3 (§8.2). السجع and the four book licences (two sukūns, tanwīn, khazm, ḍarb) are not in v3 but are **allowed by the owner**
  (3 Nov 2026, night): a line that fits through one is سليم with `licences_used`. Two fit numbers are reported: strict (v3 only) and with
  licences. One question per licence goes to Bu Nasser (METHODOLOGY §13 Q9).

## Alternatives considered
- Keep 2s/3s as a second view: rejected; the expert does not prefer it and the owner asked for it to be dropped project-wide.
- Keep Pattern A/B on top of class references: rejected; the one consistency rule replaces it.
- Treat licences as `review: pending_licence` until ruled: proposed, then overridden by the owner (allowed, with both fit numbers reported).

## Addendum, 4 Nov 2026 — the two-sākin fold precedes the reference
The class reference is chosen on the metrical string (`engine.fold`: the second of two sākins inside one word is heard as moving,
never at the line end), not on the raw string. Reason: the owner's readings are phonetic; without the fold the same foot splits
into several strings and the majority vote fails (35/116 classes with a majority → 81/116). Strict fit now means "no fold needed".
Among forms sharing a string, the one made of basic taf'īlāt is preferred. See `docs/experiments/EXPERIMENT_LOG.md` T4/T7.
