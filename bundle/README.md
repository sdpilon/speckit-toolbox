# sdpilon SpecKit toolbox bundle

Curated OpenCode Spec Kit toolkit containing:

- **preset `opencode-ask-questions`** `2.1.0` — native OpenCode question picker
  renderings for `/speckit.clarify` and `/speckit.checklist`
- **extension `analysis-review`** `1.0.0` — interactive `/speckit.analyze`
  finding walk with an optional `after_analyze` hook
- **workflow `pipeline`** `1.1.0` (source: `sdpilon-toolbox` curated
  install-allowed workflow catalog, unmodified upstream workflow) — Guided SDD
  Pipeline chaining specify, clarify, plan, tasks, analyze, implement, and
  converge into one guided run. The pipeline is community-authored and not in
  the default install-allowed catalog, so `catalogs/workflows.json` mirrors its
  upstream metadata as an installable private catalog.
- **workflow `speckit`** `1.0.2` (source: `default`, unmodified) — Full SDD
  Cycle workflow with review gates
- **bundle `bugfix`** `1.0.3` (source: `default`, unmodified) — expands to
  extension `bug` and workflow `bugfix`
- **bundle `assess`** `1.0.0` (source: `default`, unmodified) — expands to
  extension `assess` and workflow `assess`

Register the default and toolbox catalogs in an initialized project before
install. `--install-allowed` is required for preset and extension catalogs;
project-level preset/extension catalog config replaces built-in defaults, so
include the default catalogs too:

```sh
specify preset catalog add https://raw.githubusercontent.com/github/spec-kit/main/presets/catalog.json --name default --install-allowed
specify preset catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/presets.json --name sdpilon-toolbox --install-allowed
specify extension catalog add https://raw.githubusercontent.com/github/spec-kit/main/extensions/catalog.json --name default --install-allowed
specify extension catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/extensions.json --name sdpilon-toolbox --install-allowed
specify workflow catalog add https://raw.githubusercontent.com/github/spec-kit/main/workflows/catalog.json --name default
specify workflow catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/workflows.json --name sdpilon-toolbox
specify bundle catalog add https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs/bundles.json --id sdpilon-toolbox --policy install-allowed
```

This bundle pins component versions for reproducible installs. Install it
through the catalog stack with `specify bundle install sdpilon-speckit-toolbox`,
or from a local checkout/artifact with `specify bundle install ./bundle` /
`specify bundle install dist/sdpilon-speckit-toolbox-1.2.0.zip` (the pinned
component catalogs must be registered). Build with
`specify bundle build --path bundle --output dist`.

For local development without catalogs, install components directly:

```sh
specify preset add --dev ./presets/opencode-ask-questions
specify extension add --dev ./extensions/analysis-review
```
