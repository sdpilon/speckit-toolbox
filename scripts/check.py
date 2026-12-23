#!/usr/bin/env python3
"""Check generated files, shared protocol, and manifests for the toolkit."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import build  # noqa: E402

RAW_CATALOG_BASE = "https://raw.githubusercontent.com/sdpilon/speckit-toolbox/main/catalogs"
RELEASE_TAG = "v1.2.0"
RELEASE_BASE = f"https://github.com/sdpilon/speckit-toolbox/releases/download/{RELEASE_TAG}"

REQUIRED_FILES = [
    "shared/question-protocol.md",
    "shared/templates/speckit.clarify.md",
    "shared/templates/speckit.checklist.md",
    "shared/templates/speckit.analysis-review.walk.md",
    "presets/opencode-ask-questions/preset.yml",
    "presets/opencode-ask-questions/commands/speckit.clarify.md",
    "presets/opencode-ask-questions/commands/speckit.checklist.md",
    "extensions/analysis-review/extension.yml",
    "extensions/analysis-review/commands/speckit.analysis-review.walk.md",
    "bundle/bundle.yml",
    "bundle/README.md",
    "catalogs/bundles.json",
    "catalogs/extensions.json",
    "catalogs/presets.json",
    "catalogs/workflows.json",
    "scripts/build.py",
    "scripts/check.py",
    "scripts/install-dev.sh",
    "tests/fixture-012-analysis-response.md",
    "tests/fresh-agent-validation.md",
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
]


def check_required_files() -> list[str]:
    return [
        f"missing required file: {path}" for path in REQUIRED_FILES if not (ROOT / path).is_file()
    ]


def check_protocol_fence() -> list[str]:
    text = (ROOT / "shared/question-protocol.md").read_text(encoding="utf-8")
    match = re.search(r"```json\n(.*?)\n```", text, re.DOTALL)
    if not match:
        return ["shared/question-protocol.md: missing json example fence"]
    try:
        payload = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        return [f"shared/question-protocol.md: invalid json example: {exc}"]
    if not isinstance(payload.get("questions"), list) or len(payload["questions"]) != 1:
        return ["shared/question-protocol.md: example must contain exactly one question object"]
    question = payload["questions"][0]
    if question.get("multiple") is not False:
        return ["shared/question-protocol.md: example question must set multiple: false"]
    if not question.get("options") or not question["options"][0]["label"].endswith(
        " (Recommended)"
    ):
        return ["shared/question-protocol.md: example must lead with a (Recommended) option"]
    return []


def check_generated_markers() -> list[str]:
    errors = []
    for path in build.TARGETS.values():
        if path.is_file() and build.INCLUDE_MARKER in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved include marker in {path.relative_to(ROOT)}")
    return errors


def check_preset_manifest() -> list[str]:
    errors: list[str] = []
    preset_dir = ROOT / "presets" / "opencode-ask-questions"
    manifest = (preset_dir / "preset.yml").read_text(encoding="utf-8")
    entries = re.findall(
        r'- type: ["\']?command["\']?\s+name: ["\']?([^"\'\s]+)["\']?\s+file: ["\']?([^"\'\s]+)["\']?',
        manifest,
        re.DOTALL,
    )
    if not entries:
        errors.append("presets/opencode-ask-questions/preset.yml: no command entries found")
    for name, file in entries:
        if not (preset_dir / file).is_file():
            errors.append(
                f"presets/opencode-ask-questions/preset.yml: command {name} file missing: {file}"
            )
    return errors


def check_extension_manifest() -> list[str]:
    errors: list[str] = []
    extension_dir = ROOT / "extensions" / "analysis-review"
    manifest = (extension_dir / "extension.yml").read_text(encoding="utf-8")
    commands = re.findall(
        r'- name: ["\']?(speckit\.[^"\'\s]+)["\']?\s*\n\s+file: ["\']?([^"\'\s]+)["\']?',
        manifest,
    )
    if not commands:
        errors.append("extensions/analysis-review/extension.yml: no command entries found")
        return errors
    names = set()
    for name, file in commands:
        names.add(name)
        if not re.fullmatch(r"speckit\.[a-z0-9-]+\.[a-z0-9-]+", name):
            errors.append(f"extensions/analysis-review/extension.yml: invalid command name {name}")
        if not (extension_dir / file).is_file():
            errors.append(f"extensions/analysis-review/extension.yml: command file missing: {file}")
    hook = re.search(r"after_analyze:\s*\n\s+command:\s*(\S+)", manifest)
    if not hook:
        errors.append(
            "extensions/analysis-review/extension.yml: missing after_analyze hook command"
        )
    elif hook.group(1) not in names:
        errors.append(
            "extensions/analysis-review/extension.yml: after_analyze hook references unknown "
            f"command {hook.group(1)}"
        )
    return errors


def _manifest_scalar(manifest: str, key: str) -> str | None:
    match = re.search(rf"^\s+{re.escape(key)}:\s*\"?([^\"\n]+?)\"?\s*$", manifest, re.MULTILINE)
    return match.group(1).strip() if match else None


def _catalog_entry_errors(
    catalog_name: str,
    entry_id: str,
    entry: object,
    *,
    expected_version: str | None,
    filename: str,
    package_dir: Path,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(entry, dict):
        return [f"catalogs/{catalog_name}: entry {entry_id} must be an object"]
    if entry.get("id") != entry_id:
        errors.append(f"catalogs/{catalog_name}: {entry_id} id must be {entry_id}")
    if expected_version is not None and entry.get("version") != expected_version:
        errors.append(f"catalogs/{catalog_name}: {entry_id} version must be {expected_version}")
    expected_url = f"{RELEASE_BASE}/{filename}"
    if entry.get("download_url") != expected_url:
        errors.append(f"catalogs/{catalog_name}: {entry_id} download_url must be {expected_url}")
    expected_sha = hashlib.sha256(build.package_zip_bytes(package_dir)).hexdigest()
    if entry.get("sha256") != expected_sha:
        errors.append(f"catalogs/{catalog_name}: {entry_id} sha256 does not match {filename}")
    return errors


def _check_single_entry_catalog(
    catalog_name: str,
    root_key: str,
    entry_id: str,
    *,
    expected_version: str | None,
    filename: str,
    package_dir: Path,
) -> list[str]:
    path = ROOT / "catalogs" / catalog_name
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"catalogs/{catalog_name}: invalid JSON: {exc}"]
    errors: list[str] = []
    if catalog.get("schema_version") != "1.0":
        errors.append(f"catalogs/{catalog_name}: schema_version must be 1.0")
    expected_catalog_url = f"{RAW_CATALOG_BASE}/{catalog_name}"
    if catalog.get("catalog_url") != expected_catalog_url:
        errors.append(f"catalogs/{catalog_name}: catalog_url must be {expected_catalog_url}")
    entries = catalog.get(root_key)
    if not isinstance(entries, dict) or set(entries) != {entry_id}:
        errors.append(f"catalogs/{catalog_name}: {root_key} must contain only {entry_id}")
        return errors
    errors.extend(
        _catalog_entry_errors(
            catalog_name,
            entry_id,
            entries[entry_id],
            expected_version=expected_version,
            filename=filename,
            package_dir=package_dir,
        )
    )
    return errors


def check_catalogs() -> list[str]:
    errors: list[str] = []
    preset_manifest = (ROOT / "presets/opencode-ask-questions/preset.yml").read_text(
        encoding="utf-8"
    )
    extension_manifest = (ROOT / "extensions/analysis-review/extension.yml").read_text(
        encoding="utf-8"
    )
    bundle_manifest = (ROOT / "bundle/bundle.yml").read_text(encoding="utf-8")
    preset_version = _manifest_scalar(preset_manifest, "version")
    extension_version = _manifest_scalar(extension_manifest, "version")
    bundle_version = _manifest_scalar(bundle_manifest, "version")

    errors.extend(
        _check_single_entry_catalog(
            "presets.json",
            "presets",
            "opencode-ask-questions",
            expected_version=preset_version,
            filename=f"opencode-ask-questions-{preset_version}.zip",
            package_dir=build.PRESET_DIR,
        )
    )
    errors.extend(
        _check_single_entry_catalog(
            "extensions.json",
            "extensions",
            "analysis-review",
            expected_version=extension_version,
            filename=f"analysis-review-{extension_version}.zip",
            package_dir=build.EXTENSION_DIR,
        )
    )
    errors.extend(
        _check_single_entry_catalog(
            "bundles.json",
            "bundles",
            "sdpilon-speckit-toolbox",
            expected_version=bundle_version,
            filename=f"sdpilon-speckit-toolbox-{bundle_version}.zip",
            package_dir=build.BUNDLE_DIR,
        )
    )
    return errors


def check_bundle_manifest() -> list[str]:
    errors: list[str] = []
    manifest = (ROOT / "bundle/bundle.yml").read_text(encoding="utf-8")
    if _manifest_scalar(manifest, "id") != "sdpilon-speckit-toolbox":
        errors.append("bundle/bundle.yml: id must be sdpilon-speckit-toolbox")
    if _manifest_scalar(manifest, "name") != "sdpilon SpecKit toolbox":
        errors.append("bundle/bundle.yml: name must be sdpilon SpecKit toolbox")
    bundle_version = _manifest_scalar(manifest, "version")
    if not bundle_version or not re.fullmatch(r"\d+\.\d+\.\d+", bundle_version):
        errors.append("bundle/bundle.yml: version must be semver")
    preset_manifest = (ROOT / "presets/opencode-ask-questions/preset.yml").read_text(
        encoding="utf-8"
    )
    extension_manifest = (ROOT / "extensions/analysis-review/extension.yml").read_text(
        encoding="utf-8"
    )
    preset_version = _manifest_scalar(preset_manifest, "version")
    extension_version = _manifest_scalar(extension_manifest, "version")
    for component, version in (
        ("opencode-ask-questions", preset_version),
        ("analysis-review", extension_version),
    ):
        if version and f'version: "{version}"' not in manifest:
            errors.append(
                f"bundle/bundle.yml: does not pin {component} at current version {version}"
            )
    for component in (
        "opencode-ask-questions",
        "analysis-review",
        "speckit",
        "pipeline",
        "bugfix",
        "assess",
    ):
        if f"id: {component}" not in manifest:
            errors.append(f"bundle/bundle.yml: missing component id {component}")
    expected_pins = [
        (
            "workflow",
            "speckit",
            "1.0.2",
            "default",
            r"workflows:\s*\n\s+- id: speckit\s*\n\s+version: \"1\.0\.2\"\s*\n\s+source: default",
        ),
        (
            "workflow",
            "pipeline",
            "1.1.0",
            "sdpilon-toolbox",
            r"workflows:\s*\n(?:\s+- id: [^\n]+\n\s+version: [^\n]+\n\s+source: [^\n]+\n)*\s+- id: pipeline\s*\n\s+version: \"1\.1\.0\"\s*\n\s+source: sdpilon-toolbox",
        ),
        (
            "bundle",
            "bugfix",
            "1.0.3",
            "default",
            r"bundles:\s*\n(?:\s+- id: [^\n]+\n\s+version: [^\n]+\n\s+source: [^\n]+\n)*\s+- id: bugfix\s*\n\s+version: \"1\.0\.3\"\s*\n\s+source: default",
        ),
        (
            "bundle",
            "assess",
            "1.0.0",
            "default",
            r"bundles:\s*\n(?:\s+- id: [^\n]+\n\s+version: [^\n]+\n\s+source: [^\n]+\n)*\s+- id: assess\s*\n\s+version: \"1\.0\.0\"\s*\n\s+source: default",
        ),
    ]
    for kind, component, version, source, pattern in expected_pins:
        if not re.search(pattern, manifest):
            errors.append(
                f"bundle/bundle.yml: missing {kind} pin {component} {version} from source {source}"
            )
    catalog = json.loads((ROOT / "catalogs/workflows.json").read_text(encoding="utf-8"))
    workflows = catalog.get("workflows", {})
    if set(workflows) != {"pipeline"}:
        errors.append("catalogs/workflows.json: must contain only the pipeline workflow entry")
    if workflows.get("pipeline", {}).get("id") != "pipeline":
        errors.append("catalogs/workflows.json: missing pipeline workflow entry")
    elif workflows["pipeline"].get("version") != "1.1.0":
        errors.append("catalogs/workflows.json: pipeline version must be 1.1.0")
    elif not str(workflows["pipeline"].get("url", "")).startswith("https://"):
        errors.append("catalogs/workflows.json: pipeline url must be HTTPS")
    elif workflows["pipeline"].get("requires") != {
        "speckit_version": ">=0.11.2",
        "integrations": {"any": ["claude", "copilot", "gemini", "opencode"]},
    }:
        errors.append("catalogs/workflows.json: pipeline requires must match upstream workflow.yml")
    return errors


def main() -> int:
    errors: list[str] = []
    errors.extend(check_required_files())
    errors.extend(build.check_outputs())
    errors.extend(check_protocol_fence())
    errors.extend(check_generated_markers())
    errors.extend(check_preset_manifest())
    errors.extend(check_extension_manifest())
    errors.extend(check_bundle_manifest())
    errors.extend(check_catalogs())
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    print("toolkit checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
