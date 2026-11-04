# Third-party skills vendored in `.agents/skills/`

| Skill | Source | Licence | Used for |
|---|---|---|---|
| frontend-design | Anthropic, `claude-plugins-official` plugin, copied unchanged with its `LICENSE.txt` | Apache-2.0 | Design plan for `ui/`. The brief wins (palettes, fonts, RTL, no invented content). |
| review-animations | github.com/emilkowalski/skills, commit `2d228630ba1446365f614a108cb8252f1feda202`, `SKILL.md` and `STANDARDS.md` copied unchanged with the repo's `LICENSE` | MIT (Emil Kowalski, 2026) | Step 6 motion review of `ui/`. |
| arabic-writing-skill | The «العرنجية» skill (author handle given as specailm5), copied from the owner's local skills folder: `SKILL.md`, `README.md`, `references/` | Owner states MIT. The copy carries no licence file and no `license:` line in its frontmatter; its README only says it is open for personal, commercial and research use. TODO(owner): confirm against the source repo's licence file. | Arabic text we author for the interface only. Never applied to verse, engine output or dialect. |

Not installed, by decision: ui-ux-pro-max, emil-design-eng, ibelick/ui-skills, Base UI, Radix, React Aria.
