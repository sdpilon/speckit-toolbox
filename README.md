# sdpilon SpecKit toolbox

[![License: MIT](https://flat.badgen.net/github/license/sdpilon/speckit-toolbox)](LICENSE)
[![Spec Kit](https://flat.badgen.net/badge/SpecKit/1.4.8%2B/blue)](https://github.com/github/spec-kit)
[![OpenCode](https://flat.badgen.net/badge/OpenCode/compatible/5A3FFF?icon=opencode)](https://opencode.ai)

A curated collection of Spec Kit customizations for
[OpenCode](https://opencode.ai), sharing one question-picker protocol and
packaged through Spec Kit's extension, preset, and bundle mechanisms:

- **Preset `opencode-ask-questions`** (`presets/opencode-ask-questions/`) —
  replaces the Markdown-table question rendering in `/speckit.clarify` and
  `/speckit.checklist` with the native `question` picker.
- **Extension `analysis-review`** (`extensions/analysis-review/`) — adds an
  optional interactive walk through `/speckit.analyze` findings, one question
  per finding, via the `speckit.analysis-review.walk` command and an optional
  `after_analyze` hook.
- **Bundle `sdpilon-speckit-toolbox`** (`bundle/`) — pins and installs the
  curated component set through Spec Kit's bundle mechanism.

Both packages render their question-handling text from the canonical
[`shared/question-protocol.md`](shared/question-protocol.md). Generated command
files are committed for direct installation and checked for drift.

The preset originated as a fork of
[rafagomes/spec-kit-preset-claude-ask-questions](https://github.com/rafagomes/spec-kit-preset-claude-ask-questions)
by 0xrafasec, adapted for OpenCode and rebased on Spec Kit 1.4.8. The upstream
preset targets Claude Code's `AskUserQuestion`.

## Why

Spec Kit's default `clarify`/`checklist` flows render questions as Markdown
tables, and `/speckit.analyze` reports findings as a batch for later
remediation. OpenCode has a native `question` picker for exactly this kind of
interaction: one question at a time, one-of-N selection, recommended option
first, and free-form answers.

## Packages

### Preset: `opencode-ask-questions`

| Command | Behavior |
| --- | --- |
| `/speckit.clarify` | Asks up to 5 clarification questions, one at a time, using the picker with a recommended option and reasoning. |
| `/speckit.checklist` | Asks initial contextual questions in one batched picker (up to 3), then up to 2 follow-ups. |

### Extension: `analysis-review`

| Provided item | Behavior |
| --- | --- |
| Command `speckit.analysis-review.walk` | Reads the latest `/speckit.analyze` response (excluding `Next Actions`/remediation footer), extracts walkable issues, orders them Critical → High → Medium → Low, and handles one finding per turn with a focused summary plus one single-question `question` call. Read-only: no artifacts are edited during the walk. Ends with a decision recap and an offer to apply remediation. |
| Hook `after_analyze` (optional) | After `/speckit.analyze` reports, offers “Walk through the analysis findings interactively?” and points to `/speckit.analysis-review.walk`. The analyze report format is unchanged. |

The walk command is self-contained and can also be invoked directly. It skips
contrived questions when a finding has only one defensible remediation, records
dismissed pickers as skipped, and preserves finding IDs, severities, locations,
and report order within a severity.

### Bundle: `sdpilon-speckit-toolbox`

`bundle/bundle.yml` pins:

- `opencode-ask-questions` `2.1.0` (preset)
- `analysis-review` `1.0.0` (extension)
- `speckit` `1.0.2` (default Full SDD Cycle workflow, source `default`)
- `pipeline` `1.1.0` (Guided SDD Pipeline workflow, source `sdpilon-toolbox`)
- `bugfix` `1.0.3` bundle (source `default`; expands to extension `bug` + workflow `bugfix`)
- `assess` `1.0.0` bundle (source `default`; expands to extension `assess` + workflow `assess`)

It targets the `opencode` integration and is the curated one-command install
setup. The `catalogs/` directory publishes install-allowed catalogs for the
preset, extension, and bundle release zips, plus the unmodified upstream
`pipeline` workflow (which is community-authored and not in the default
install-allowed workflow catalog).

Register the default catalogs and the toolbox catalogs in an initialized project
before installing. `--install-allowed` is required for preset and extension
catalogs; project-level preset/extension catalog config replaces the built-in
default stack, so include the default catalogs too:

```sh
specify preset catalog add https://raw.githubusercontent.com/github/spec-kit/main/presets/catalog.json --name default --install-allowed
specify preset catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/presets.json --name sdpilon-toolbox --install-allowed
specify extension catalog add https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.json --name default --install-allowed
specify extension catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/extensions.json --name sdpilon-toolbox --install-allowed
specify workflow catalog add https://raw.githubusercontent.com/github/spec-kit/main/workflows/catalog.json --name default
specify workflow catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/workflows.json --name sdpilon-toolbox
specify bundle catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/bundles.json --id sdpilon-toolbox --policy install-allowed
```

From the toolbox checkout, validate and build the bundle:

```sh
specify bundle validate --path bundle
specify bundle build --path bundle --output dist
```

In the initialized project (with the catalogs registered), install it by ID or
from the local build (the catalogs are still required for pinned references):

```sh
specify bundle install sdpilon-speckit-toolbox
# or:
specify bundle install <path-to-toolbox>/dist/sdpilon-speckit-toolbox-1.2.0.zip
```

Installing through `specify bundle install` resolves pinned components through
the active Spec Kit catalogs. For local development without catalogs, install
the component directories directly with `--dev` (below).

## Local installation and development

Build release archives with `python3 scripts/build.py --dist`:

```text
dist/opencode-ask-questions-<version>.zip     # preset.yml at archive root
dist/analysis-review-<version>.zip            # extension.yml at archive root
dist/sdpilon-speckit-toolbox-<version>.zip    # bundle.yml + README.md
```

Install both components from a local checkout in development mode:

```sh
specify preset add --dev ./presets/opencode-ask-questions
specify extension add --dev ./extensions/analysis-review
# or: ./scripts/install-dev.sh
```

From the `v1.2.0` release assets:

```sh
specify preset add --from https://github.com/sdpilon/speckit-toolbox/releases/download/v1.2.0/opencode-ask-questions-2.1.0.zip
specify extension add analysis-review --from https://github.com/sdpilon/speckit-toolbox/releases/download/v1.2.0/analysis-review-1.0.0.zip
```

Verify with `specify preset info opencode-ask-questions` and
`specify extension info analysis-review`. Remove with
`specify preset remove opencode-ask-questions` and
`specify extension remove analysis-review`.

## How it works

`shared/question-protocol.md` is the single source for the picker contract:

- lead with the full question and a `Why it matters:` line;
- put the recommended option first, label it ` (Recommended)`, and explain
  why in that option's description;
- keep `header` short (≤30 chars); no letter/number prefixes; no
  `Custom`/`Other`/`Short` option; `multiple: false`;
- fall back to a recommendation plus compact Markdown table when the picker
  is unavailable;
- treat a dismissed picker as skipped;
- allow batching only where the calling workflow explicitly requests it.

`python3 scripts/build.py` expands `{{question-protocol}}` in
`shared/templates/*.md` into:

```text
presets/opencode-ask-questions/commands/speckit.clarify.md
presets/opencode-ask-questions/commands/speckit.checklist.md
extensions/analysis-review/commands/speckit.analysis-review.walk.md
```

`python3 scripts/check.py` verifies generated files are in sync, the shared JSON
example parses and follows the recommended-option convention, and the package
and bundle manifests reference existing command files and pinned component
versions.

### Compatibility

- ✅ **Spec Kit 1.4.8+** for both components; the extension uses the standard
  extension command + `after_analyze` hook mechanism.
- ✅ **OpenCode** with the built-in `question` tool. Without it, the commands
  fall back to Markdown tables and still complete.
- ⚠️ The preset conflicts with any other preset that also overrides
  `speckit.clarify` or `speckit.checklist`; only the last preset applied wins
  for a given command.
- ❌ Not useful for Claude Code or other agents without OpenCode's `question`
  tool (the fallback table works, but you lose the picker).

## Repository layout

```text
bundle/                                  # sdpilon-speckit-toolbox bundle manifest + README
catalogs/                                # install-allowed preset/extension/bundle/workflow catalogs
extensions/analysis-review/              # analysis-review extension package
presets/opencode-ask-questions/          # opencode-ask-questions preset package
shared/question-protocol.md              # canonical picker/question contract
shared/templates/                        # source templates with {{question-protocol}}
scripts/                                 # build.py, check.py, install-dev.sh
tests/                                   # 012 fixture + fresh-agent validation checklist
```

```sh
python3 scripts/build.py          # render command files
python3 scripts/check.py          # verify sync/manifests/bundle pins/catalog digests
python3 scripts/build.py --dist   # build reproducible dist/*.zip release artifacts
```

See [`tests/fresh-agent-validation.md`](tests/fresh-agent-validation.md) for the
fresh-agent acceptance checklist and [`CONTRIBUTING.md`](CONTRIBUTING.md) for
the development loop, future customization layout, and release process.

## Versioning

- Preset `opencode-ask-questions`: 2.1.0 (shared protocol layout).
- Extension `analysis-review`: 1.0.0.
- Bundle `sdpilon-speckit-toolbox`: 1.2.0.

See [`CHANGELOG.md`](CHANGELOG.md) for history.

## Contributing

Issues and PRs are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the
development loop, testing workflow, and release process.

## License

[MIT](LICENSE) © 2026 0xrafasec (upstream) and sdpilon (OpenCode adaptation).

Spec Kit is a project of GitHub, Inc., licensed under MIT. This toolbox is an
independent community contribution and is not officially affiliated with or
endorsed by GitHub or OpenCode.
