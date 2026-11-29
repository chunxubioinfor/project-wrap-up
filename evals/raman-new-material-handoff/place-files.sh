#!/usr/bin/env bash
# Copies the mock repo and builds a clean, fully pushed history (local bare "origin"). No tags.
set -eu
cp -R "$(dirname "$0")/files/." .
ORIGIN="$(cd .. && pwd)/ramanfit-origin.git"
rm -rf "$ORIGIN"; git init -q --bare "$ORIGIN"
git init -q -b main
git config user.name "Nora Lind"; git config user.email "nora@example.dk"
c() { d="$1"; m="$2"; shift 2; git add -- "$@"; GIT_AUTHOR_DATE="$d 10:00" GIT_COMMITTER_DATE="$d 10:00" git commit -qm "$m"; }
c 2026-09-02 "Project skeleton and plan" pyproject.toml .gitignore docs/PLAN.md src/ramanfit/__init__.py src/ramanfit/io.py
c 2026-09-10 "ALS baseline (lam=1e5, p=0.01, tuned on 20 spectra)" src/ramanfit/baseline.py
c 2026-09-25 "Lorentzian fits for D, G, 2D" src/ramanfit/fit.py bands.yaml
c 2026-10-12 "Batch CLI and tests" src/ramanfit/cli.py tests/test_fit.py data/example/
c 2026-10-30 "v1.0.0: README, progress notes" README.md docs/PROGRESS.md
git remote add origin "$ORIGIN"; git push -q -u origin main
