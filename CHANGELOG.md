# Changelog

## 1.2.0 - 2026-12-23

### Added

- Bundled the default `speckit` workflow (v1.0.2) and the default `bugfix` (v1.0.3) and `assess` (v1.0.0) bundles in `bundle/bundle.yml`.
- Added install-allowed catalogs for the custom preset (`catalogs/presets.json`), extension (`catalogs/extensions.json`), and bundle (`catalogs/bundles.json`) release zips, enabling `specify bundle validate` and catalog-based `specify bundle install sdpilon-speckit-toolbox`.
- Documented registering the default and toolbox preset, extension, workflow, and bundle catalogs, including the required `--install-allowed` flag for preset and extension catalogs.

### Changed

- Slimmed `catalogs/workflows.json` to the `pipeline` entry only; default official workflows now resolve directly from the default catalog.
- Fixed the `pipeline` catalog entry's `requires.integrations` metadata to match the upstream workflow manifest so catalog-based installation succeeds.
- Made `dist/*.zip` builds reproducible and extended `scripts/check.py` to verify catalog version pins, release URLs, and SHA-256 digests against the built package sources.
- Bumped bundle `sdpilon-speckit-toolbox` to `1.2.0`.

## 1.1.0 - 2026-12-22

### Added

- Bundled the unmodified **Guided SDD Pipeline** (`pipeline` v1.1.0) in `bundle/bundle.yml`.
- Added `catalogs/workflows.json`, an install-allowed private workflow catalog mirroring the pinned upstream `pipeline` metadata plus the default official workflows.
- Added `workflows` pin and catalog verification to `scripts/check.py`.

### Changed

- Bumped bundle `sdpilon-speckit-toolbox` to `1.1.0`.

## 1.0.0 - 2026-12-22

### Added

- New standalone repository `sdpilon/speckit-toolbox` containing the preset, extension, shared question protocol, and curated bundle `sdpilon-speckit-toolbox` (`bundle/bundle.yml`).
- `scripts/install-dev.sh` for installing both components into the current Spec Kit project.
- Bundle packaging via `python3 scripts/build.py --dist` and `specify bundle build --path bundle --output dist`.

### Changed

- Package layout is now `presets/opencode-ask-questions/` and `extensions/analysis-review/`; manifest repository metadata points to `sdpilon/speckit-toolbox`.

## 2.1.0 - 2026-12-22

### Added

- Added the `analysis-review` extension (`1.0.0`): optional `after_analyze` hook and `speckit.analysis-review.walk` command that walks the full `/speckit.analyze` response (minus `Next Actions`) one finding per single-question picker call, read-only, in severity order.
- Extracted the shared question-picker protocol to `shared/question-protocol.md`, rendered into both packages by `scripts/build.py`, with `scripts/check.py` drift/manifest checks and release zip building.
- Added the Feature 012 analysis fixture and fresh-agent validation checklist under `tests/`.

### Changed

- Repository layout now separates installable packages under `preset/` and `extension/` (preset release zip layout unchanged; local dev install path is now `./preset`).

## 2.0.2 - 2026-12-08

### Changed

- Picker questions now lead with the question and a plain `Why it matters:` line.
- Recommended option reasoning moved into the recommended option's description, with a longer explanation.
- Removed Markdown bold markers and option letter prefixes from picker strings.
- No preset behavior changes.

## 2.0.1 - 2026-12-08

### Changed

- Updated README badges to use Badgen, including the dynamic repository license badge and the OpenCode icon.
- Fixed badge rendering through GitHub's image proxy.

### Notes

- No preset behavior changes; this is a documentation release.

## 2.0.0 - 2026-12-07

OpenCode fork, based on the upstream 1.0.0 preset.

### Added

- OpenCode `question` picker support for `/speckit.clarify` and `/speckit.checklist`.
- Recommended option first, with the label ending in ` (Recommended)` and reasoning in the question text.
- Free-form answers through the picker's automatic input field.
- Markdown-table fallback when `question` is unavailable, permission-denied, or cancelled.
- Batched initial questions for `/speckit.checklist` (up to 3 in one call, follow-ups up to 2).

### Changed

- Rebased both command overrides on the Spec Kit 1.4.8 core commands, preserving extension hooks, constitution loading, question-quality rules, checklist ownership, and `TEMPLATE_CONTENT`.
- Preset id is now `opencode-ask-questions`; the preset targets OpenCode only.
- Minimum Spec Kit version is now `>= 1.4.8`.

### Removed

- Claude Code `AskUserQuestion` rendering.
- The explicit `Short` / `Custom` picker options; OpenCode provides free-form input automatically.

### Attribution

- Forked from [rafagomes/spec-kit-preset-claude-ask-questions](https://github.com/rafagomes/spec-kit-preset-claude-ask-questions) 1.0.0 by 0xrafasec.

## Upstream history

### 1.0.0 - 2026-04-13

- Initial release.
- Overrides `speckit.clarify` to use Claude Code's `AskUserQuestion` picker instead of Markdown-table rendering.
- Overrides `speckit.checklist` to use `AskUserQuestion` for the Option / Candidate / Why It Matters selection.
