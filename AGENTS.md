# AGENTS.md

The canon is PATTERN-CORE.md; references/ expand it; nothing else is
normative. Rules are enforced mechanically by `make ci`
(check-canon.py + voice-lint); details live in the canon files below.

## Where the truth lives

| Concern | File |
|---|---|
| Pattern canon | `PATTERN-CORE.md` |
| Domain references | `references/` |
| Mechanical gates | `scripts/` |
| Decisions | `adr/` |
| Changelog | `CHANGELOG.md` |

## Rules

Patterns carry an ID, a Failure line, and a maturity stamp citing its
source; refusals and baseline changes need an `adr/` entry; IDs must
resolve (grep before inventing); decision-graph blocks use the fixed
K:/M:/A:/R: format (`scripts/route.py` parses it); llms.txt regenerates
on structure change; no em-dashes, fillers, or hedges; estate repos
declare adoption in `PATTERN_ADOPTION.md` per `references/adoption-format.md`.
