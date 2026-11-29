#!/usr/bin/env bash
# Copies the mock repo and builds its git history (no remote, one uncommitted edit, one untracked file).
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
git config user.name "Mads Jensen"; git config user.email "mads@example.dk"
c() { d="$1"; m="$2"; shift 2; git add -- "$@"; GIT_AUTHOR_DATE="$d 10:00" GIT_COMMITTER_DATE="$d 10:00" git commit -qm "$m"; }
c 2026-08-20 "initial commit" README.md PLAN.md .gitignore requirements.txt
c 2026-08-28 "data prep" src/prepare_data.py data/processed/merged.csv .env
c 2026-09-04 "baseline" src/baseline.py results/baseline.json
c 2026-09-12 "rf model" src/train_rf.py results/metrics.json notebooks/exploration.ipynb
c 2026-09-18 "sweep" src/sweep.py
c 2026-09-20 "update" figures/feature_importance.png docs/ PROGRESS.md
# later work that never made it into PROGRESS.md
python3 - <<'PY'
p = "src/train_rf.py"; s = open(p).read()
s = s.replace("import pandas as pd\n", "import numpy as np\nimport pandas as pd\n", 1)
s = s.replace("df.yield_t_ha, test_size=0.2)", "np.log(df.yield_t_ha), test_size=0.2)  # log target")
open(p, "w").write(s)
PY
c 2026-10-15 "log target" src/train_rf.py
echo "# try spatial CV" >> src/train_rf.py
printf 'import pandas as pd\ndf = pd.read_csv("data/processed/merged.csv")\nprint(df.groupby("year").yield_t_ha.mean())\n' > scratch_test.py
