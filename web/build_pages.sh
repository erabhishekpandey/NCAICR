#!/usr/bin/env bash
# Rebuild the GitHub Pages copy of the website from core/first_content.py.
set -euo pipefail
cd "$(dirname "$0")"
DATA_DIR="$(mktemp -d)"
trap 'rm -rf "$DATA_DIR"' EXIT
export DATA_DIR DEBUG=1
python manage.py setup_site
python manage.py export_site --url "${1:-https://erabhishekpandey.github.io/NCAICR/}"
