#!/usr/bin/env bash

# Stops if something fails
set -Eeuo pipefail

# Resolves project directory
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
cd "$PROJECT_ROOT"

# Checks for an existing virtual environment
if [[ ! -d "$PROJECT_ROOT/.venv" ]]; then
    python3.13.17 -m venv .venv # Creates venv at .venv
fi

# Install dependencies into venv
source .venv/Scripts/activate
python3 -m pip install -e ".[all]"