## Specification Analysis Report

| ID | Category | Severity | Location(s) | Summary | Recommendation |
|----|----------|----------|-------------|---------|----------------|
| U1 | Underspecification | HIGH | `contracts/verification.md:10-42`; `tasks.md:108-114` (T016–T022) | The gate contract lists checks and T022 says “run against the guide command blocks,” but no task defines how the gate reads, extracts, or cross-checks commands from `docs/live-cutover-guide.md`. | Define in `contracts/verification.md` and T016/T018/T022 whether the gate parses fenced rehearsal blocks or verifies an explicit command-to-check mapping. |
| I1 | Inconsistency | HIGH | `plan.md:291-293`; `contracts/verification.md:35`; `tasks.md:110` (T018) | Primary-only verification scope conflicts: plan says “preflight/rollback subset,” while verification requires preflight/apply/rollback and T018 includes post-cutover checks/window refusal for both variants. | Pick one exact primary-only scope and apply it consistently across plan, contract, T018, and the guide. |
| U2 | Underspecification | MEDIUM | `contracts/guide.md:84`; `research.md:74-91`; `tasks.md:72` (T006) | Live manifest preparation allows `--scope .` or “documented scoped fallback,” but the fallback and manifest-finding resolution workflow are not specified as exact command blocks. | Specify the canonical live `migrate plan` command and any exact fenced fallback commands and expected outcomes. |
| U3 | Underspecification | MEDIUM | `data-model.md:65`, `data-model.md:107-108`; `tasks.md:108-111` | `fake-gitleaks` and `sync`/`hook install`/`secrets allow` wrapper behavior appear optional/reserved, with no task or gate check deciding whether the guide exercises them. | Remove `fake-gitleaks` if not in scope, or define which sync/hook/secrets checks the guide/gate run and add task coverage. |
| I2 | Inconsistency | MEDIUM | `spec.md:112`, `spec.md:227-230`, `spec.md:286-288`; `plan.md:41-45` | Terminology “cutover acceptance gate” ambiguously refers to the 011 `scripts/verify-cutover.py` gate and the 012 `scripts/verify-cutover-guide.py` gate. | Use qualified names consistently across spec, plan, tasks, and contracts. |
| COV1 | Coverage | HIGH | `data-model.md:75-77`; `tasks.md:55`, `tasks.md:89-90` | Constrained canonical fields `Rehearsal Sandbox State.SANDBOX_HOST`, `SANDBOX_PATH`, and `SANDBOX_PORT` are not explicitly cited as `data-model.md` `Entity.field` references in any task. | Cite exact canonical fields and constraints in T002/T011/T019. |
| U4 | Underspecification | LOW | `data-model.md:130-160`, `data-model.md:164-165`; `contracts/verification.md:18-42`; `tasks.md:111` | The data model defines an evidence JSON shape but allows exact check IDs/live field names to vary; verification fixes check IDs but not all live field names. | Make the evidence schema canonical in `data-model.md` and align T019/contracts. |

### Coverage Summary Table

| Requirement Key | Has Task? | Task IDs | Notes |
|---|---|---|---|
| FR-001 | Yes | T001, T005, T008, T009, T016 | Guide path and pointer coverage. |
| FR-002 | Yes | T005, T006, T007, T014, T018 | Live + rehearsal lifecycle sections. |
| FR-012 | Yes | T018, T022, T024 | Command validation; linkage detail under U1. |
| SC-004 | Yes | T018, T022, T024 | Command/outcome matching; U1 applies. |

### Constrained-Field Coverage

| Field (`Entity.field`) | Canonical Location | Implementing Task IDs | Coverage / Consistency Notes |
|---|---|---|---|
| `Rehearsal Sandbox State.SANDBOX_HOST`, `.SANDBOX_PATH`, `.SANDBOX_PORT` | `data-model.md:75-77` | T002, T011, T019 | Semantics aligned, but no explicit `Entity.field` + `data-model.md` citations in tasks. |
| `Operator Guide Document` required sections | `data-model.md:20-28` | T005–T007, T014 | Content tasks map generally; no explicit section-field citations. |

**Constitution Alignment Issues:** None found.

**Unmapped Tasks:** None; all tasks map to at least one requirement or success criterion.

### Metrics

- **Total Requirements**: 26
- **Total Tasks**: 25
- **Coverage %**: 100%
- **Ambiguity Count**: 4
- **Duplication Count**: 0
- **Critical Issues Count**: 0

## Next Actions

- Resolve the HIGH findings before `/speckit.implement`.
- Then address the MEDIUM scope items and LOW evidence note.

Would you like me to suggest concrete remediation edits for the top issues?
