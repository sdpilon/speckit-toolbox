# sdpilon SpecKit toolbox bundle

Curated OpenCode Spec Kit toolkit containing:

- **preset `opencode-ask-questions`** `2.1.0` — native OpenCode question picker
  renderings for `/speckit.clarify` and `/speckit.checklist`
- **extension `analysis-review`** `1.0.0` — interactive `/speckit.analyze`
  finding walk with an optional `after_analyze` hook

This bundle pins component versions for reproducible installs. Install it from
a local checkout/artifact with `specify bundle install ./bundle` (requirements:
the component catalogs must contain the pinned component versions), or build
with `specify bundle build --path bundle --output dist`.

For local development without catalogs, install components directly:

```sh
specify preset add --dev ./presets/opencode-ask-questions
specify extension add --dev ./extensions/analysis-review
```
