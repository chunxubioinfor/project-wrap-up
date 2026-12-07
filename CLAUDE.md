# project-wrap-up

A Claude Code plugin (with its own marketplace) that walks a user through closing out a research or code project and writes a hand-off `WRAP-UP.md` + `WRAP-UP.html`. Published at github.com/chunxubioinfor/project-wrap-up.

This is a tool repo, not a research project: no `project-log/` here.

## Layout

- `skills/project-wrap-up/SKILL.md`: the workflow Claude follows. Details per stage are in `references/checks.md`; the hand-off structure is in `assets/WRAP-UP.template.md`.
- `skills/project-wrap-up/scripts/`: `scan_repo.py` (read-only repo scan), `tree.py` (annotated folder tree), `render_html.py` (markdown → HTML, needs `markdown`). The first two are standard library only and must stay that way, so they run on any cluster.
- `skills/project-wrap-up/assets/report.css`: one colour per section of the hand-off; keep the dark-mode block in sync.
- `.claude-plugin/`: `plugin.json` (name, version), `marketplace.json`, `icon.png`. Same layout as the user's project-log-skill repo; keep it that way.
- `evals/`: three mock projects. Each case's `place-files.sh` builds its repo and git history; assertions are in `graders/`.
- `install.sh`: manual install for machines without the plugin system.
- `.github/demo.gif`: the README's demo, cut from the promo video (built in `~/Projects/project-wrap-up-social`). Keep it small (~1 MB): it ships with every install.

## Working on it

- Check the skill: `claude plugin validate .`
- Try the scripts on a mock repo: run a case's `place-files.sh` in an empty temp folder, then e.g. `python3 skills/project-wrap-up/scripts/scan_repo.py <that folder>`.
- Render a preview: `uv run --no-project --with markdown python skills/project-wrap-up/scripts/render_html.py <WRAP-UP.md> -o /tmp/preview.html`
- Run the tests (real model runs, costs tokens; ask first): `claude plugin eval . --allow-tools Write,Edit,Bash --scaffold`
- Mock projects must not contain anything that looks like a real secret (GitHub push protection blocks it) or real organisations' names.

## What the user decided

Keep these unless the user changes them:

- The wrap-up is a staged process: check, report, fix only what the user approves, re-check. The audit stays in the conversation.
- The final document holds only what a successor needs: summary, annotated tree, reproduce and reuse (including a new dataset), lessons, loose ends. No "Start here" block, no check tables.
- Checkpoints are short, about one screen each.
- The HTML is colour-coded per section and loads nothing from the network.
- The plugin has its own marketplace, separate from project-log.

## Releasing

1. Bump `version` in `.claude-plugin/plugin.json`.
2. Add an entry to `CHANGELOG.md`.
3. Run `claude plugin validate .`
4. Commit and push to `main`. Ask the user before pushing.

Users update with `/plugin marketplace update project-wrap-up`.
