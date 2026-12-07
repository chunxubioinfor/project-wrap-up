# project-wrap-up

A [Claude Code](https://claude.com/claude-code) skill for closing out a research or code project properly, so that a successor, another group, or you in two years can understand it, trust it, rerun it and use it on new data.

You say *"let's wrap up this project"*. Claude then walks you through six checks, one at a time. At each one it shows what's wrong and proposes fixes, applies only the fixes you approve, and re-checks. At the end it writes a hand-off document, `WRAP-UP.md`, plus a self-contained `WRAP-UP.html`.

<p align="center"><img src=".github/demo.gif" width="460" alt="The six checks stamped one by one on a receipt, then the hand-off packed into a box addressed to the successor"></p>

## What it does

**1. Six check stages, in order.** Each stage ends with a short checkpoint: what it found, the fixes it proposes, and what needs your decision.

| Stage | What it checks |
|---|---|
| 1 Plan vs. done | Every plan item is done (with the output opened and looked at), dropped with a recorded reason, or carried over. |
| 2 Notes & log | PROGRESS.md / [project-log](#works-with-project-log) / notes cover the git history, the claims match the files, the numbers look plausible, and no open item is forgotten. |
| 3 Git | Uncommitted work, tracked secrets, `.gitignore`, large files, a remote the successor can actually reach, stray branches. |
| 4 README & docs | The README answers a newcomer's questions and its commands work. Each AI-written doc is kept, merged, archived or deleted. |
| 5 Reproducibility | Runs it for real in a fresh environment: dependencies, hard-coded paths, seeds, figure scripts, and what fails silently on new data. |
| 6 Archive | What to deposit (e.g. Zenodo, institutional data repository), what to delete, and a final tag. |

**2. The hand-off document** (`WRAP-UP.md` + `WRAP-UP.html`):

1. **Summary**: question, approach, main results, where they live. Brief.
2. **Project structure**: an annotated folder tree.
3. **Reproduce and reuse**: setup, the exact commands that reproduce each result (run and checked during stage 5), and how to run it on a new dataset (input format, the parameters tuned to the original data, and what fails silently).
4. **Lessons learned**
5. **Loose ends and open ideas**, including anything you chose to leave open.

The audit stays in the conversation. The document holds only what a successor needs. The HTML loads nothing from the network, so it still opens from an archive years later.

**3. Commit, tag, push**: each only with your yes.

### Ground rules the skill follows

- **Reports first, fixes only what you approve.** It never commits, pushes, deletes or tags without asking.
- **Decisions that are yours stay yours:** which license, rotating a leaked key, rewriting git history, what to tell your supervisor.
- **Fixes what blocks the hand-off; suggests the rest.** Broken commands, missing dependencies and wrong notes get fixed. Refactors become suggestions.
- **Never overwrites committed results with a rerun.** Reruns go to `results/rerun-<date>/`.
- **Grades on evidence, not on what the notes claim.** If PROGRESS.md says "results in `results/sweep.csv`", it opens that file.

## Install

In Claude Code:

```text
/plugin marketplace add chunxubioinfor/project-wrap-up
/plugin install project-wrap-up@project-wrap-up
```

That's it. If the skill doesn't show up straight away, restart Claude Code.

To update, run `/plugin marketplace update project-wrap-up`, then restart Claude Code. To remove it, run `/plugin uninstall project-wrap-up@project-wrap-up`.

<details>
<summary>Manual install (no plugin system, or on a cluster)</summary>

```bash
git clone https://github.com/chunxubioinfor/project-wrap-up ~/Projects/project-wrap-up
~/Projects/project-wrap-up/install.sh     # copies the skill to ~/.claude/skills/project-wrap-up
```

Run `install.sh` again after `git pull`. Don't clone into `~/.claude/skills/` itself; `install.sh` refuses to run from there. If the cluster can't reach GitHub, copy `~/.claude/skills/project-wrap-up/` across from your laptop, e.g. with `rsync`.
</details>

### Requirements

- Claude Code, git, and Python 3.8+. The checks use only the standard library, so they work on any machine.
- [uv](https://docs.astral.sh/uv/) or the `markdown` package (`pip install --user markdown`) to build `WRAP-UP.html`. Without either, you still get `WRAP-UP.md`.

## Use

In the project you want to close out, ask in your own words, for example:

- "I'm finishing this project and a new master student takes over in January. Can you do a proper wrap-up?"
- "This project is going in the drawer. Check the log is complete and correct, and give me the final wrap-up."
- "Another group wants to run this on their own data. Wrap up the repo for them."

Claude picks up the skill from requests like these. You can also invoke it directly with `/project-wrap-up`.

Plan for a conversation of a few rounds: you answer each checkpoint with "approve all", "a and c", or "leave it". On a small repo the whole wrap-up takes 10–20 minutes, mostly spent running things.

## Works with project-log

If the repo keeps a structured log in `project-log/` (from the project-log skill), stage 2 audits it too. Missing or wrong entries are fixed by *adding* entries (corrections, closing entries), never by editing old ones. The project-log page is the project's timeline; `WRAP-UP.html` is the hand-off. They are separate on purpose.

## What's inside

```text
project-wrap-up/
├── .claude-plugin/
│   ├── plugin.json                 # plugin name, version, description
│   └── marketplace.json            # lets /plugin marketplace add find it
├── skills/project-wrap-up/
│   ├── SKILL.md                    # the workflow Claude follows
│   ├── references/checks.md        # what each stage checks, typical fixes, when it passes
│   ├── assets/
│   │   ├── WRAP-UP.template.md     # structure of the hand-off document
│   │   └── report.css, report.js   # style and behaviour of WRAP-UP.html
│   └── scripts/
│       ├── scan_repo.py            # read-only scan: git state, secrets, paths, docs, open log items
│       ├── tree.py                 # annotated folder tree for the hand-off
│       └── render_html.py          # WRAP-UP.md → WRAP-UP.html
├── evals/                          # test cases (see below)
├── install.sh                      # manual install without the plugin system
└── CHANGELOG.md
```

The scripts are read-only, apart from `render_html.py`, which writes the HTML. They use only the Python standard library, except that `render_html.py` needs `markdown`.

## Tests

`evals/` has three mock projects with planted problems, each in the folder layout used by `claude plugin eval`:

| Case | What it checks |
|---|---|
| `crop-yield-handoff` | A messy ML repo with a committed API key, results its notes claim but that don't exist, a contradicting AI-written doc, hard-coded paths, and no remote. |
| `pv-degradation-project-log` | A repo with a project-log: its headline number is stale, PROGRESS.md and the log disagree, the README command is broken, and commits are unpushed. |
| `raman-new-material-handoff` | A clean repo handed to a group working on a different material. The skill must not invent problems, and must spot the material-specific settings. |

Each case builds its repo (with git history) from `place-files.sh`. The assertions are in `graders/`. To run them with Claude Code (v2.1.269 or later), from a clone of this repo:

```bash
claude plugin eval . --allow-tools Write,Edit,Bash --scaffold
```

These are real model runs and cost tokens. The names, numbers and the API key in the mock projects are made up.

## License

[MIT](LICENSE) © 2026 Chunxu Han
