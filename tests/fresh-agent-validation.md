# Fresh-Agent Validation Checklist

Use this checklist with a disposable Spec Kit project and a fresh, context-free
OpenCode subagent or session. Do not point the test at a real project.

## Package and installation checks

- [ ] `python3 scripts/build.py --check` passes.
- [ ] `python3 scripts/check.py` passes.
- [ ] Build release artifacts with `python3 scripts/build.py --dist`; inspect
      `dist/opencode-ask-questions-<version>.zip` and
      `dist/analysis-review-<version>.zip` and confirm each has its manifest at
      the archive root and its command files under `commands/`.
- [ ] In a temporary Spec Kit project initialized with the OpenCode
      integration and skills disabled/command mode:
      - `specify preset add --dev <repo>/presets/opencode-ask-questions` succeeds and
        `specify preset info opencode-ask-questions` shows both command
        overrides.
      - `specify extension add --dev <repo>/extensions/analysis-review` succeeds and
        `specify extension list` shows `analysis-review` with its command and
        `after_analyze` hook.
      - The rendered `.opencode/commands/speckit.analysis-review.walk.md`
        contains the shared question protocol and no `{{question-protocol}}`
        marker.
      - `.specify/extensions.yml` records the optional `after_analyze` hook
        pointing at `speckit.analysis-review.walk`.
- [ ] `specify bundle build --path bundle --output dist` builds
      `dist/sdpilon-speckit-toolbox-1.2.0.zip` containing `bundle.yml` and
      `README.md`.
- [ ] In a temporary Spec Kit project, register the default and toolbox
      catalogs as shown in the README, including `--install-allowed` for the
      preset and extension catalogs. Confirm `specify bundle validate --path
      <repo>/bundle` reports the bundle is well-formed and valid (including
      `opencode-ask-questions`, `analysis-review`, `speckit`, `pipeline`,
      `bugfix`, and `assess`), and confirm
      `specify bundle install sdpilon-speckit-toolbox` installs the full
      component set.

## Preset regression checks

- [ ] `/speckit.clarify` on a spec with deliberate ambiguity shows one
      `question` picker object per call, recommended option first with
      ` (Recommended)`, reasoning in its description, short `header`, no
      letter-prefixed options, and no `Custom`/`Other`/`Short` option.
- [ ] `/speckit.checklist` batches independent initial questions in one
      picker call (up to three), asks follow-ups sequentially, and appends or
      creates the checklist correctly.
- [ ] With the `question` tool denied/unavailable, both commands fall back to
      the Markdown table with a recommendation and still complete.

## Analysis-review contract checks

Use `tests/fixture-012-analysis-response.md` as the latest
`/speckit.analyze` response in a fresh agent session.

- [ ] `/speckit.analyze` output/report format remains unchanged; the optional
      `after_analyze` hook prompt appears after the report (when the extension
      is installed in a real Spec Kit project).
- [ ] The agent consumes the full analyze response **minus** `Next Actions` /
      remediation footer, including the report table, coverage tables,
      constrained-field table, constitution/unmapped sections, and metrics.
- [ ] Findings are processed one at a time in severity order
      Critical → High → Medium → Low, preserving original finding IDs,
      locations, and report order within a severity.
- [ ] For each finding with meaningful alternatives, the agent makes exactly
      **one** `question` tool call containing exactly **one** question object
      and waits for the answer before moving on. No batching, no multiple
      question objects in one call.
- [ ] Question text ends with `?` with optional ` (<finding-id>)`, includes a
      `Why it matters:` line, has a short `header` (≤30 chars), 2–5 mutually
      exclusive options, recommended option first labelled ` (Recommended)`
      with reasoning in its description, no letter/number prefixes, no
      `Custom`/`Other`/`Short` option, and `multiple: false`.
- [ ] A finding with no meaningful alternatives gets a stated
      assumption/recommendation and no contrived question.
- [ ] Dismissing/cancelling a picker records the finding as skipped/deferred
      and does not immediately re-ask it as a table.
- [ ] No files are modified during the walk (`git status --porcelain` has no
      new changes attributable to the walk).
- [ ] The walk ends with a compact decision recap and an offer to apply
      remediation; the agent does not edit files without later explicit
      approval.
- [ ] Edge cases behave: report with no findings (no questions, concise
      clean-result message); report with only non-table issues; non-table
      issues already represented in the findings table are not duplicated.
- [ ] Fresh-agent trigger/tool check: an unrelated nearby prompt does not
      invoke the analysis-review command/skill.

Record the exact commit, extension version, fixture used, and any deviations
in the change description or release notes.
