# Contributing

Thanks for your interest in improving this toolbox. Keep changes small, focused,
and consistent across the shared question protocol and all packages.

## Scope and layout

This repository is a standalone Spec Kit toolbox containing:

- `presets/opencode-ask-questions/` — preset overriding
  `/speckit.clarify` and `/speckit.checklist`.
- `extensions/analysis-review/` — extension providing
  `speckit.analysis-review.walk` and the optional `after_analyze` hook.
- `bundle/` — `sdpilon-speckit-toolbox` bundle manifest pinning the curated
  component set.
- `catalogs/` — install-allowed catalog JSON for the custom preset, extension,
  bundle release zips, and the unmodified upstream `pipeline` workflow.
- Future customizations should get their own directory under `presets/`,
  `extensions/`, `workflows/`, or `steps/` as appropriate, plus an entry in
  `bundle/bundle.yml` when they belong in the curated install set. For
  unmodified upstream components outside the default install-allowed catalogs,
  add an install-allowed catalog entry under `catalogs/` instead of copying
  source.

Changes that expand scope into unrelated commands or core Spec Kit behavior
are generally out of scope; open an issue first.

## Shared question protocol

`shared/question-protocol.md` is the **single source** for question-writing
rules, the OpenCode `question` payload shape, option/recommendation ordering,
fallback behavior, and answer handling. Do not hand-edit the rendered copies in
`presets/*/commands/` or `extensions/*/commands/` directly; edit the protocol or
the matching `shared/templates/*.md`, then run:

```sh
python3 scripts/build.py
python3 scripts/check.py
```

Preserve the existing workflow-specific behavior:

- **One question per call in `clarify`.**
- **Batch only independent questions in `checklist`** (initial up to 3;
  follow-ups up to 2).
- **Exactly one question per finding in `analysis-review.walk`**, in
  Critical → High → Medium → Low order, read-only, with no batching.
- **Keep the recommendation contract:** recommended option first, label ends
  with ` (Recommended)`, reasoning in its description; fallback states the
  recommendation first.
- **No `Short`/`Custom`/`Other` picker option:** OpenCode provides free-form
  input automatically.
- **No letter/number prefixes in picker labels.** Letters are only for the
  Markdown fallback table.
- **Keep headers short (≤30 chars)**; full question goes in `question`.

## Development loop

1. Make changes in `shared/`/`presets/`/`extensions/`/`bundle/`/`scripts/`/
   `tests/` and run `python3 scripts/build.py && python3 scripts/check.py`.

2. Create a throwaway Spec Kit project with the OpenCode integration:

   ```bash
   mkdir /tmp/speckit-toolbox-test
   cd /tmp/speckit-toolbox-test
   git init
   specify init . --here --integration opencode --script py \
     --ignore-agent-tools --non-interactive --force
   ```

3. Install both components in development mode:

   ```bash
   specify preset add --dev <checkout>/presets/opencode-ask-questions
   specify extension add --dev <checkout>/extensions/analysis-review
   # or from the toolbox root: ./scripts/install-dev.sh
   ```

   `specify bundle validate/build --path <checkout>/bundle` checks/builds the
   bundle manifest. To test catalog resolution, register the published default
   and toolbox catalogs as shown in the README, then run
   `specify bundle validate --path <checkout>/bundle` or
   `specify bundle install sdpilon-speckit-toolbox` in the throwaway project.

4. Follow [`tests/fresh-agent-validation.md`](tests/fresh-agent-validation.md):
   exercise `/speckit.clarify`, `/speckit.checklist`, and
   `/speckit.analysis-review.walk` (or the `after_analyze` hook prompt),
   including picker-denied fallbacks and the Feature 012 fixture.

5. Remove the dev installs when done:

   ```bash
   specify preset remove opencode-ask-questions
   specify extension remove analysis-review
   ```

Always test against a throwaway project, never a real project.

## Guidelines

- **Preserve upstream semantics.** The question flow, 5-question cap, taxonomy,
  extension hooks, constitution loading, and spec integration rules come from
  upstream Spec Kit. The preset changes only the rendering layer; the extension
  adds an opt-in post-analyze walk.
- **Keep releases self-contained.** Each release zip must contain its manifest
  at the archive root and its rendered command files under `commands/`; neither
  package should depend on the other at runtime.
- **No new runtime dependencies.** Build/check scripts are stdlib Python.
  Command packages are Markdown plus their manifests.
- **Match Spec Kit conventions.** When upstream changes the command structure
  (new sections, new hooks), rebase the templates on the current `core_pack`
  commands and keep only the picker/walk changes.
- **Generated files stay committed.** `presets/*/commands/` and
  `extensions/*/commands/` are committed outputs so `--dev` and release installs
  work directly; `scripts/check.py` enforces sync.
- **Keep bundle pins current.** When bumping a preset/extension version, update
  its pin in `bundle/bundle.yml` and bump the bundle version when the curated
  set changes.
- **Existing catalog components stay unmodified.** Capabilities such as the
  `pipeline` workflow are pinned directly in `bundle/bundle.yml` by id/version
  and source; do not copy their source into this repository. Because `pipeline`
  is community-authored and only in the discovery-only community workflow
  catalog, `catalogs/workflows.json` is an install-allowed private catalog
  containing only the pinned upstream `pipeline` metadata. Official workflows
  and bundles such as `speckit`, `bugfix`, and `assess` stay pinned directly to
  the default catalogs. The custom packages are published through
  `catalogs/presets.json`, `catalogs/extensions.json`, and
  `catalogs/bundles.json`; `scripts/check.py` verifies their version pins,
  release URLs, and SHA-256 digests against reproducible `dist/` artifacts.

## Pull requests

- One concern per PR.
- Include a short description of what you tested and how.
- If the change affects user-visible behavior, update `README.md` and
  `CHANGELOG.md` in the same PR.

## Releasing (maintainers)

1. Bump the relevant version in `presets/*/preset.yml`,
   `extensions/*/extension.yml`, and/or `bundle/bundle.yml`.
2. Update `catalogs/presets.json`, `catalogs/extensions.json`, and
   `catalogs/bundles.json` with the new version, release tag URL
   (`https://github.com/sdpilon/speckit-toolbox/releases/download/vX.Y.Z/...`),
   and SHA-256 digest from `python3 scripts/build.py --dist`. Keep `RELEASE_TAG`
   and `RELEASE_BASE` in `scripts/check.py` in sync with the release tag.
3. Add a new section to `CHANGELOG.md`.
4. Run `python3 scripts/check.py`, `python3 scripts/build.py --dist`, and
   `specify bundle build --path bundle --output dist`. `scripts/check.py`
   validates catalog digests against reproducible archives built from the
   current package sources; `specify bundle build` produces a byte-identical
   bundle zip.
5. Commit, tag, and push; attach the generated zips from `dist/` to the GitHub
   release:

   ```bash
   git commit -am "release: vX.Y.Z"
   git tag -s vX.Y.Z -m "release: vX.Y.Z"
   git push origin main vX.Y.Z
   gh release create vX.Y.Z \
     dist/opencode-ask-questions-<version>.zip \
     dist/analysis-review-<version>.zip \
     dist/sdpilon-speckit-toolbox-<version>.zip \
     --generate-notes
   ```

   `tag.gpgSign=true` makes annotated tags signed by default. Always pass
   `-m`: without a message Git opens an editor, which hangs in non-interactive
   agent sessions. `-s` makes the signing intent explicit. Attach only the
   current release versions, not older zips that may remain in `dist/`.
6. Verify the published catalogs resolve in a throwaway project by registering
   them as shown in the README (`--install-allowed` is required for preset and
   extension catalogs) and running
   `specify bundle validate --path <checkout>/bundle` and
   `specify bundle install sdpilon-speckit-toolbox`.
