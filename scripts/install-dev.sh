#!/usr/bin/env bash
# Install the local toolbox components into the current Spec Kit project.
set -euo pipefail

if [ ! -f .specify/init-options.json ] && [ ! -d .specify ]; then
    echo "install-dev: run from a Spec Kit project directory" >&2
    exit 1
fi
if ! command -v specify >/dev/null 2>&1; then
    echo "install-dev: specify CLI not found" >&2
    exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
specify preset add --dev "$ROOT/presets/opencode-ask-questions"
specify extension add --dev "$ROOT/extensions/analysis-review"
