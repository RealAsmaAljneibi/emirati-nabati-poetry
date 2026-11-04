# Emirati Poetry interface (الشعر الإماراتي)

A critic, rhythm-and-rhyme mentor and lexical workbench. The interface never writes, completes or fixes a verse: the
editor has no autocomplete and no inline replacement, and every result is evidence for the poet to weigh.

React 18, TypeScript, Vite, Tailwind 3.4, react-router, lucide-react. Fonts (IBM Plex Sans Arabic, Amiri) are
self-hosted through `@fontsource`, so the app makes no external calls.

## Run

```
make ui-dev      # install and start the dev server
make ui-test     # vitest, eslint and the type-check
cd ui && npm run build
```

## Where things are

| Path | What it holds |
|---|---|
| `src/registry/` | The 6 segments, 9 buckets (حِزم) and 74 features. Everything on screen comes from here. |
| `src/engine/` | `EngineAdapter` interface, `mockAdapter` (default), `httpAdapter` (stub, unwired) |
| `src/i18n/` | Every UI string, Arabic first (`strings.ar.ts`, `strings.en.ts`) |
| `src/components/`, `src/pages/` | The three states: Home, Segment buckets, Bucket workspace (features are tabs) |
| `src/lib/spans.ts` | Maps engine offsets onto the poet's exact text |
| `dev-fixtures/` | Empty on purpose (see its README) |

## Flip a feature's status

Open `src/registry/features.ts`, find the feature's row and change its sixth field (the status), for example from
`"capstone"` to `"phase1"`. To open a workspace the feature also needs an `engineId` other than `none` in its
`engine/mode` field. Bucket badges and counts are derived, so nothing else changes. The registry tests check the live
set, so update `PHASE1` in `tests/registry-integrity.test.ts` in the same change. Who sees a feature is its `audience`
(segment ids), set in the same row.

## Plug in the real engine

1. Fill in the endpoint in `src/engine/httpAdapter.ts` (`TODO(owner)`).
2. Pass `httpAdapter` to `AppProvider` in `src/main.tsx` instead of the mock.
3. Return the shapes in `src/engine/types.ts`. Offsets are into the text exactly as typed, with diacritics counted as
   separate code units.

With the mock adapter every analysis answers "engine not connected": it never invents spans, words or poets.

## Rules the tests enforce

No banned vocabulary, no composer affordance, "gharadh" spelling, one expert, and the product name only as "Emirati Poetry / الشعر الإماراتي", WCAG AA contrast in
both themes, the exact registry counts (per bucket and per segment), the ten live features, and no partner institution
named in `ui/` or `docs/`.

## Open items

- `TODO(owner)`: confirm that s6 belongs behind the locked curation gate; supply the engine endpoint; check the Arabic
  wording of `stumble-tracker`; make `rare-word` live if the sourced lexicon is ready by Nov; confirm that sending a
  correction request stays open while only the expert reviews.
- `TODO(expert)`: the Socratic questions (`src/i18n/socratic.ts`), the glossary and the note codes for rhythm findings.
- `TODO(verify)`: data-protection rules for minors' data before building `student-analytics`.
