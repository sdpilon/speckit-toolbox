#!/usr/bin/env python3
"""Render shared question protocol into package command files and release zips."""

from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "shared"
PROTOCOL = SHARED / "question-protocol.md"
TEMPLATES = SHARED / "templates"
PRESET_DIR = ROOT / "presets" / "opencode-ask-questions"
EXTENSION_DIR = ROOT / "extensions" / "analysis-review"
BUNDLE_DIR = ROOT / "bundle"
DIST_DIR = ROOT / "dist"

INCLUDE_MARKER = "{{question-protocol}}"

TARGETS = {
    "speckit.clarify.md": PRESET_DIR / "commands" / "speckit.clarify.md",
    "speckit.checklist.md": PRESET_DIR / "commands" / "speckit.checklist.md",
    "speckit.analysis-review.walk.md": (
        EXTENSION_DIR / "commands" / "speckit.analysis-review.walk.md"
    ),
}


def render_template(name: str) -> str:
    template = TEMPLATES / name
    text = template.read_text(encoding="utf-8")
    match = re.search(r"(?m)^([ \t]*)\{\{question-protocol\}\}[ \t]*$", text)
    if not match:
        raise ValueError(f"{template} is missing {INCLUDE_MARKER}")
    indent = match.group(1)
    protocol = PROTOCOL.read_text(encoding="utf-8").strip("\n")
    indented = "\n".join(indent + line if line.strip() else "" for line in protocol.splitlines())
    rendered = text[: match.start()] + indented + text[match.end() :]
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


def expected_outputs() -> dict[Path, str]:
    return {TARGETS[name]: render_template(name) for name in TARGETS}


def write_outputs() -> None:
    for path, content in expected_outputs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"rendered {path.relative_to(ROOT)}")


def check_outputs() -> list[str]:
    errors: list[str] = []
    for path, content in expected_outputs().items():
        if not path.is_file():
            errors.append(f"missing generated file: {path.relative_to(ROOT)}")
            continue
        actual = path.read_text(encoding="utf-8")
        if actual != content:
            errors.append(
                f"generated file out of sync: {path.relative_to(ROOT)} "
                "(run python3 scripts/build.py)"
            )
    return errors


def manifest_version(manifest: Path) -> str:
    for line in manifest.read_text(encoding="utf-8").splitlines():
        match = re.match(r'^\s+version:\s*"?([^"\s]+)"?\s*$', line)
        if match:
            return match.group(1)
    raise ValueError(f"version not found in {manifest}")


FIXED_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def package_zip_bytes(package_dir: Path) -> bytes:
    """Return a reproducible zip archive for *package_dir*."""
    files = sorted(path for path in package_dir.rglob("*") if path.is_file())
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            arcname = path.relative_to(package_dir).as_posix()
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if path.stat().st_mode & 0o111 else 0o644
            info.external_attr = mode << 16
            archive.writestr(info, path.read_bytes())
    return buffer.getvalue()


def package_zip(package_dir: Path, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(package_zip_bytes(package_dir))
    print(f"built {destination.relative_to(ROOT)}")
    return destination


def build_dist() -> list[Path]:
    write_outputs()
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    return [
        package_zip(
            PRESET_DIR,
            DIST_DIR / f"opencode-ask-questions-{manifest_version(PRESET_DIR / 'preset.yml')}.zip",
        ),
        package_zip(
            EXTENSION_DIR,
            DIST_DIR / f"analysis-review-{manifest_version(EXTENSION_DIR / 'extension.yml')}.zip",
        ),
        package_zip(
            BUNDLE_DIR,
            DIST_DIR / f"sdpilon-speckit-toolbox-{manifest_version(BUNDLE_DIR / 'bundle.yml')}.zip",
        ),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify generated command files match shared templates without writing",
    )
    parser.add_argument(
        "--dist",
        action="store_true",
        help="render command files and build release zips in dist/",
    )
    args = parser.parse_args(argv)

    if args.check:
        errors = check_outputs()
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        if errors:
            return 1
        print("generated command files are up to date")
        return 0

    write_outputs()
    if args.dist:
        build_dist()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
