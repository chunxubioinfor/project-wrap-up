# The six check stages

Each stage lists what to **check**, the usual **fixes** to propose, and when it **passes**. Read the stage you are on. Facts from `scan_repo.py` are referred to as `scan.<field>`.

## Contents
1. Plan vs. done
2. Progress notes and log
3. Git hygiene
4. README and docs
5. Reproducibility
6. Archive

---

## 1. Plan vs. done

**Check.**
- Find the plan, looking in this order:
  - files named PLAN / ROADMAP / TODO / proposal / brief (`scan.docs` with `role_guess: plan`)
  - the threads and their `goal` in `project-log/project.yaml`, and open `plan` entries
  - a Goals or Scope section in the README
  - CLAUDE.md
  - the first commit messages

  If the plan changed over time, use the latest version. If there is no plan anywhere, say so and reconstruct the goals from the README and notes, marked as reconstructed. Don't invent a plan to grade against.
- For each item, look for the output (file, figure, function, test, commit) and open it. Done means the output exists and you looked at it. A note saying "done" isn't enough.
- An item that was dropped counts as dropped only if a decision is written down somewhere. If it was silently abandoned, it's not done.
- Also list substantial work the plan never mentioned. That is often where the real result is.

**Fixes to propose.** Most gaps here aren't fixed by editing files. They need a decision from the user: do it now, record it as dropped (with the reason, in the notes), or carry it into §5 as a loose end.

**Passes when.** Every plan item is done, dropped with a recorded reason, or explicitly carried over to §5.

## 2. Progress notes and log

The notes (PROGRESS.md, handoff notes, project-log entries, lab notes) are the project's memory. Check that they are complete and correct.

**Check: complete.**
- Compare the git history (`scan.git.recent_commits`) with the notes. Commits that changed results, methods or data but have no note are gaps.
- Compare the last note's date with the last commit's date. A gap of weeks means the final stretch is undocumented.
- Open loops: `scan.project_log.open_loops`, plus TODO / next / follow up / check items in PROGRESS.md. Each one is either closed, still open (it goes to §5), or obsolete.

**Check: correct.**
- Check every concrete claim (a number, "results in X", "fixed Y") against the file or commit it refers to. At least check the claims that the summary will rely on.
- Look at the numbers themselves, not only whether they match. Watch for:
  - a value hard-coded in a results file instead of computed
  - every item shifting by exactly the same amount after a change
  - a metric computed on different test sets for different models
  - a test set that was also used for tuning
- Look for statements that later work contradicts.
- Notes written by different assistants often disagree. List the disagreements; don't pick a side silently.

**Fixes to propose.**
- Add the missing notes.
- Correct wrong claims, or mark them unverified.
- Update stale headline numbers.
- Close or carry over open loops.

If `project-log/` exists, use the project-log skill to make these changes. Its entries are append-only: a correction is a new `correction` entry, and a closed loop is an entry that `--resolves` it. Never edit an existing entry. Keep PROGRESS.md and the log consistent. Don't log a claim you couldn't verify (e.g. a result whose code is missing) as a result: log it as unverified, or leave the plan open.

**Passes when.** The notes cover the work in git, every claim you checked is backed up or marked unverified, and no loop is open without being carried over.

## 3. Git hygiene

**Check.**
- `scan.git.uncommitted` / `untracked`: work that belongs in the project, or junk?
- `scan.git.secret_like_tracked_files` and `scan.possible_secrets`. Never print a secret's value.
- `scan.git.large_tracked_files`: GitHub rejects files over 50 MB.
- `.gitignore` covers data, outputs, environments (`.venv`, `__pycache__`, `.ipynb_checkpoints`, `.DS_Store`), and secrets (`.env`).
- Remote: does one exist, and can the successor reach it? A remote that is a local path, or a private repo they have no access to, doesn't count.
- `scan.git.branches` and stashes: merged, abandoned, or holding unsaved work?

**Fixes to propose.**
- Commit the real work and ignore or delete the junk.
- Secrets: stop tracking the file (`git rm --cached`) and add it to `.gitignore`. Tell the user the key is still in the history and must be **rotated**. Whether to rewrite history is the user's call; never do it without an explicit request.
- Large files: ignore them and deposit them elsewhere (stage 6), or use Git LFS.
- Remote: suggest where to create one (GitHub, the institution's GitLab). Creating it and pushing wait for the final step.
- Branches: merge, delete, or document each one.

**Passes when.** No real work is uncommitted, no secrets are tracked, `.gitignore` is adequate, and every branch and stash is accounted for. Pushing and tagging happen at the very end.

## 4. README and docs

**Check the README.** Read it as a newcomer with 10 minutes to spare. Can they find:
- what this is
- how to install it
- how to run it
- where the data comes from
- what is in each folder
- the main results
- the license, and how to cite it

Check every command and path in the README against the repo. A renamed script or a removed flag is a broken instruction.

**Check other docs.** Projects worked on with chatbots collect many .md files: summaries, analyses, plans, "FINAL_REPORT_v2.md". For each doc in `scan.docs` (skip the README, LICENSE and project-log entries):
- Say in one line what it is, and whether it looks AI-written.
- Check one or two of its concrete claims against the code.
- Propose one action:
  - **Keep**: useful and accurate.
  - **Merge**: useful, but belongs in the README or another doc.
  - **Archive**: move to `docs/archive/`; historical, not current.
  - **Delete**: duplicate or wrong.

**Fixes to propose.**
- Draft the README sections that are missing or wrong. Keep the README short: point to WRAP-UP.md for the full handoff.
- Add a LICENSE. Which one is the user's (or institution's) choice, so ask; never pick one. A license that is already chosen but whose file is incomplete (e.g. cut-off MIT text) is an ordinary fix: propose restoring the standard text under the existing copyright line, and show the change.
- Add a CITATION.cff if the work will be cited.
- Carry out the doc actions the user approves.

**Passes when.** The README answers the newcomer's questions and every command in it works. Every doc has an agreed action, and the actions are done.

## 5. Reproducibility

The aim is that the commands going into §3 of WRAP-UP.md have actually been run and work.

**Check.**
- **Environment.** Is there a `requirements.txt`, `pyproject.toml`, `environment.yml`, `uv.lock` or `renv.lock`? Compare what the code imports (`grep -rhoE "^(import|from) \w+" --include=*.py | sort -u`, and notebooks) with what is declared. A package that is imported but not declared is a failure. Versions that aren't pinned are a warning for a finished project.
- **Paths.** `scan.hardcoded_absolute_paths` break on any other machine.
- **Data.** Can a stranger obtain every input? Raw data that isn't in git is fine if the README says where to get it.
- **Entry points.** Each key result has one command or script that produces it. Notebooks that must be run in an unstated order count against this.
- **Seeds.** Every random step (splits, model init, sampling, bootstrap) has a fixed seed.
- **Figures.** Every figure in the repo has a script that makes it.
- **Run it.**
  - Set up a fresh environment from the declared dependencies, outside the repo or in a scratch copy, so the repo doesn't fill with build files.
  - Try the install on the newest stable Python as well as the one the project used (`uv venv --python 3.x` makes this cheap). Pinned packages often have no wheels for a new Python, and a successor will usually have a newer one. If it fails, propose capping `requires-python` and say so in §3 Setup.
  - Run the tests and the cheap entry points.
  - Compare the output with the numbers in the notes and the summary.
  - Don't start long jobs, cluster jobs, or anything that writes outside the repo. For those, write down the command and its expected runtime, and ask the user whether to run it.
- **New data.** Work out from the code, not the notes:
  - where data enters (`read_csv`, `open(`, `np.load`, config keys)
  - what the code assumes about the input: columns, units, time zone, sort order, sampling, value ranges, peak spacing
  - which parameters were tuned to the original data

  Anything that would fail *silently* on other data matters most. If it's cheap, test the assumption on a small synthetic input.

**Fixes to propose.**
- Declare and pin the dependencies.
- Replace absolute paths with relative paths or config entries.
- Add seeds.
- Add the missing figure scripts.
- Add a single "run everything" entry point if it's simple to do.

Re-run after fixing.

**Passes when.** Setup and the key-result commands ran from a clean environment and gave the expected outputs, or the user accepted a documented exception ("needs the cluster; command and expected output are in §3"). Unexpected numbers are explained or carried over to §5.

## 6. Archive

**Check.** What should be preserved outside the repo, and what shouldn't be kept?
- Data and large outputs that the results depend on: where do they live now, and will they still exist in five years? A personal laptop or a group drive is not an archive.
- Scratch files, superseded outputs, duplicated docs, temporary notebooks.
- A citable snapshot: a tag, and a deposit such as Zenodo, DTU Data or the institution's repository, with a DOI if the work will be cited.

**Fixes to propose.** A list in three parts:
- **Archive / deposit:** what, where, and what link to add to the README.
- **Delete:** what, and why it is safe to delete. Check that nothing references it first.
- **Keep as is.**

Carry out the deletions and moves the user approves. Deposits usually need the user (an account, a login, a license decision). Give them the exact steps and the files to upload.

**Passes when.** Every item on the list has been done, or the user decided to leave it, in which case it goes to §5 with the reason.
