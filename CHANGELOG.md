# Changelog

## 0.1.0 (2026-11-29)

First release.

- Six check stages (plan, notes & log, git, README & docs, reproducibility, archive), each with a short checkpoint; fixes are applied only after approval.
- Hand-off document `WRAP-UP.md` (summary, annotated project tree, reproduce and reuse, lessons learned, loose ends) and a self-contained, colour-coded `WRAP-UP.html`.
- Scripts: `scan_repo.py` (read-only repo scan), `tree.py` (annotated folder tree), `render_html.py` (markdown to HTML).
- Three mock-project test cases in `evals/`, runnable with `claude plugin eval`.
- Packaged as a Claude Code plugin with its own marketplace; `install.sh` for machines without the plugin system.
