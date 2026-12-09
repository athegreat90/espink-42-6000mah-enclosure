#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
base=${CAD_ENVIRONMENT:-"$PWD/../ai-cad-environment"}
args=(--locked --python python3.12 --default-index https://pypi.org/simple)
for flag in "$@"; do
    case "$flag" in
        --offline) args+=(--offline) ;;
        *) printf 'Unknown option %s\n' "$flag" >&2; exit 2 ;;
    esac
done
command -v openscad >/dev/null || {
    echo 'Provision OpenSCAD from the host distribution or approved Cloud package helper.' >&2
    exit 1
}
command -v uv >/dev/null || { echo 'Provision official uv 0.13.9.' >&2; exit 1; }
export UV_SYSTEM_CERTS=true UV_PYTHON_DOWNLOADS=never
if [[ -d "$base/.cache/uv" && -z "${UV_CACHE_DIR:-}" ]]; then
    export UV_CACHE_DIR="$base/.cache/uv"
else
    export UV_CACHE_DIR="${UV_CACHE_DIR:-$PWD/.cache/uv}"
fi
export UV_PROJECT_ENVIRONMENT="$PWD/.venv"
uv sync "${args[@]}"
openscad --version
.venv/bin/python -V
