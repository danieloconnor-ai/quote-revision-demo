#!/usr/bin/env bash
set -euo pipefail

tested=${1:?tested image reference required}
candidate=${2:?promotion candidate required}
if [[ ! "$tested" =~ ^[^@[:space:]]+@sha256:[0-9a-f]{64}$ || "$candidate" != "$tested" ]]; then
  echo "Promotion refused: candidate must match the staged repository and digest." >&2
  exit 1
fi
