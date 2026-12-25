#!/bin/sh
# Pack the release files. See scripts/package.py
cd "$(dirname "$0")/.." && exec "${PYTHON:-python3}" scripts/package.py
