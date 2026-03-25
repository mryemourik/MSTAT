#!/usr/bin/env bash
set -euo pipefail

python3 -m pip install -r requirements.txt
pyinstaller --noconfirm --windowed --name mstat_clone_app run_app.py

echo "Executable disponible dans dist/mstat_clone_app/"
