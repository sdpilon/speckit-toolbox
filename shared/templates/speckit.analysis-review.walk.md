---
description: "Walk through the current /speckit.analyze findings interactively, one finding per question with recommended options."
---

# Walk Through `/speckit.analyze` Findings

## User Input

```text
$ARGUMENTS
```

If the input names specific finding IDs or filters, walk only those matching findings/items while preserving the report order and severity ordering below. Otherwise walk all walkable items from the report.

## Operating Constraints

- **Strictly read-only during the walk**: do not edit `spec.md`, `plan.md`, `tasks.md`, `data-model.md`, contracts, checklists, or any other file, and do not run mutating commands.
- Do not rerun `/speckit.analyze` or alter its report format. Use the most recent `/speckit.analyze` response in this conversation; if none is present, stop and tell the user to run `/speckit.analyze` first.
- The input is the **entire** `/speckit.analyze` response **except** the `## Next Actions` section and any closing remediation offer/footer. That includes:
  - the `## Specification Analysis Report` findings table (primary source),
  - `Coverage Summary Table`, `Constrained-Field Coverage`, `Constitution Alignment Issues`, `Unmapped Tasks`, and `Metrics` as context and as possible non-table issues.
- Do not treat `Next Actions` or remediation suggestions as findings to ask about; they are derived proposals, not separate issues.

## Build the walk list

1. Extract every walkable finding from the full report:
   - Take each row from the `Specification Analysis Report` findings table, preserving its finding ID, category, severity, artifact locations, summary, and recommendation.
   - From the other report sections, include only concrete unresolved issues not already represented in the findings table (for example a reported constitution conflict, an unmapped task, or an uncovered constrained field). Give such an item a stable label derived from its section (for example `Constitution-1`, `Unmapped-1`, `Field:<Entity.field>`) and preserve its section/location. Do not invent findings from context, counts, or sections that explicitly report no issues.
2. Deduplicate by finding ID when present, otherwise by identical location and issue; keep the fullest wording.
3. Order items **Critical → High → Medium → Low**. Within the same severity, preserve the report's order (stable by ID). Items without an assigned severity follow the Low items in report order with a note that severity was unspecified.
4. If no walkable issues exist, report that cleanly and stop without asking questions.

## Question protocol

{{question-protocol}}

## Walk: one finding per turn

For each finding in order:

1. Give a focused summary: finding ID, severity, exact file/line or artifact locations, the conflict/ambiguity/coverage gap, and why it matters.
2. If the finding has no meaningful alternatives (only one defensible remediation exists), state the assumption/recommendation and skip a contrived question instead of inventing options.
3. Otherwise make **exactly one** OpenCode `question` tool call containing **exactly one question object** for that finding. Never batch findings, and never include multiple question objects in one call. Follow the question protocol above; include the finding ID as the optional parenthesized suffix, use 2–5 mutually exclusive remediation/tradeoff options with the recommended option first and labelled ` (Recommended)`, and put its reasoning in its `description`.
4. Wait for the user's answer before moving to the next finding. Record the decision in memory (finding ID → chosen option/answer, assumption, or skipped/deferred).
5. If the user dismisses or cancels the picker, record the finding as skipped/deferred; do not immediately re-ask it as a Markdown table. Continue to the next finding.

## After the walk

- Confirm no files were modified during the read-only walk.
- Output a compact decision recap (for example a Markdown table with finding ID, severity, and recorded decision/skip). If there were no findings, say so briefly.
- Offer to apply the recorded remediation decisions to the relevant artifacts in a follow-up; do not edit any files unless the user explicitly approves and asks you to apply them.
