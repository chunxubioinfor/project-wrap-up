#!/usr/bin/env bash
# Copies the mock repo and builds its history: pushed to a local bare "origin" up to 2 Oct,
# then 2 unpushed commits (clipping fix that changed the numbers), plus an unmerged branch.
set -eu
cp -R "$(dirname "$0")/files/." .
ORIGIN="$(cd .. && pwd)/pvdeg-origin.git"
rm -rf "$ORIGIN"; git init -q --bare "$ORIGIN"
git init -q -b main
git config user.name "Ida Holm"; git config user.email "ida@example.dk"
c() { d="$1"; m="$2"; shift 2; git add -- "$@"; GIT_AUTHOR_DATE="$d 10:00" GIT_COMMITTER_DATE="$d 10:00" git commit -qm "$m"; }
# state before the clipping fix
cp pvdeg/filters.py /tmp/_pv_filters.$$; cp config.yaml /tmp/_pv_cfg.$$; cp results/degradation_rates.csv /tmp/_pv_res.$$
python3 - <<'PY'
import re
p = "pvdeg/filters.py"; s = open(p).read()
s = re.sub(r"    if cfg.get\(\"exclude_clipping\"\):\n.*\n", "", s); open(p, "w").write(s)
p = "config.yaml"; s = open(p).read(); s = s.replace("  exclude_clipping: true\n", ""); open(p, "w").write(s)
import csv
rows = list(csv.reader(open("results/degradation_rates.csv")))
with open("results/degradation_rates.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(rows[0])
    for sid, r in rows[1:]: w.writerow([sid, round(float(r) + 0.0775, 3)])
PY
c 2026-09-01 "loader, filters, yoy estimator" README.md pyproject.toml LICENSE .gitignore pvdeg/ tests/ run_all.py config.yaml project-log/project.yaml project-log/entries/2026-09-01T0930-progress-project-started.md
c 2026-09-10 "fix: scada timestamps are utc" pvdeg/load.py project-log/entries/2026-09-10T1400-bug-scada-timestamps-are-utc.md
c 2026-09-15 "first fleet run" results/degradation_rates.csv project-log/entries/2026-09-15T1600-result-fleet-median-degradation.md project-log/entries/2026-09-15T1610-followup-clear-sky-threshold-sensitivity.md
c 2026-09-16 "plans" project-log/entries/2026-09-16T1000-plan-compare-yoy-with-stl.md project-log/entries/2026-09-16T1010-plan-uncertainty-bootstrap.md
git checkout -q -b soiling-exp
printf 'def rain_events(df, min_mm=2.0):\n    """Days with at least min_mm precipitation (needs a rain gauge column)."""\n    return df[df.precip_mm >= min_mm].index.normalize().unique()\n' > pvdeg/soiling.py
c 2026-09-20 "soiling: rain event detection" pvdeg/soiling.py
git checkout -q main
c 2026-09-22 "pause soiling" project-log/entries/2026-09-22T1100-detour-soiling-paused.md
git add PROGRESS.md; GIT_AUTHOR_DATE="2026-10-02 10:00" GIT_COMMITTER_DATE="2026-10-02 10:00" git commit -qm "progress notes"
git remote add origin "$ORIGIN"; git push -q -u origin main soiling-exp
# unpushed, unlogged: clipping fix that moved the fleet median to about -0.70
cp /tmp/_pv_filters.$$ pvdeg/filters.py; cp /tmp/_pv_cfg.$$ config.yaml; cp /tmp/_pv_res.$$ results/degradation_rates.csv
rm -f /tmp/_pv_filters.$$ /tmp/_pv_cfg.$$ /tmp/_pv_res.$$
c 2026-10-20 "exclude inverter clipping" pvdeg/filters.py config.yaml results/degradation_rates.csv
printf '\n# fleet median printed with 2 decimals\n' >> run_all.py
c 2026-10-21 "tidy" run_all.py
