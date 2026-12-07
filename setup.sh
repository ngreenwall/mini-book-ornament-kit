#!/usr/bin/env bash
# One-time setup for the cover scripts (Mac or Linux).
# Makes a Python "virtual environment" (a private folder of Python packages) at .venv,
# installs the packages from requirements.txt into it, and builds the example print sheet
# to prove everything works.
set -euo pipefail
cd "$(dirname "$0")"

# Find a Python 3.10 or newer.
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Need Python 3.10 or newer. Mac: brew install python@3.12   Others: python.org/downloads"
  exit 1
fi
echo "Using $($PY --version)"

# On a Mac, Desktop and Documents may sync to iCloud. A folder ending in .nosync is skipped by
# iCloud, so the real venv is .venv.nosync and .venv points to it.
if [ ! -e .venv ]; then
  "$PY" -m venv .venv.nosync
  ln -s .venv.nosync .venv
fi
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt

# Smoke test: build a throwaway sheet with the example book.
cd cover-art/scripts
../../.venv/bin/python make_wrap_sheet.py /tmp/mini-book-setup-test.pdf --books example >/dev/null
echo "Setup done. Test sheet: /tmp/mini-book-setup-test.pdf"
