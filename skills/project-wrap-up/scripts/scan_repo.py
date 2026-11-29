#!/usr/bin/env python3
"""Collect the mechanical facts a project wrap-up needs, as JSON on stdout.

Standard library only (Python 3.8+). Read-only: never changes the repo.

    python3 scan_repo.py [repo_root]

Everything here is a fact to check, not a verdict: the wrap-up decides what matters.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime

SKIP_DIRS = {".git", ".venv", "venv", "env", "node_modules", "__pycache__", ".ipynb_checkpoints",
             ".mypy_cache", ".pytest_cache", ".tox", "site-packages", ".idea", ".vscode"}
CODE_EXT = {".py", ".r", ".R", ".sh", ".ipynb", ".jl", ".m", ".yaml", ".yml", ".toml", ".cfg", ".json", ".ini"}
DOC_EXT = {".md", ".txt", ".rst", ".docx", ".pdf", ".org"}
BIG_TRACKED = 10 * 1024 * 1024   # GitHub warns at 50 MB, but 10 MB in git is already worth a look
SECRET_NAMES = re.compile(r"(^|/)(\.env(\..*)?|id_rsa|id_ed25519|.*\.pem|.*\.key|credentials.*|secrets?\..*)$", re.I)
SECRET_TEXT = re.compile(
    r"(AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_\-]{20,}|ghp_[A-Za-z0-9]{30,}|xox[bp]-[A-Za-z0-9-]{10,}"
    r"|(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*['\"][^'\"\s]{8,}['\"])", re.I)
ABS_PATH = re.compile(r"""['"](/Users/[^'"]+|/home/[^'"]+|[A-Za-z]:\\\\[^'"]+|/mnt/[^'"]+|/scratch/[^'"]+|/work\d*/[^'"]+)['"]""")
KEY_FILES = {
    "readme": r"^readme(\.\w+)?$", "license": r"^(license|licence|copying)(\.\w+)?$",
    "citation": r"^citation\.(cff|bib|md)$", "gitignore": r"^\.gitignore$",
    "changelog": r"^changelog(\.\w+)?$", "contributing": r"^contributing(\.\w+)?$",
}
ENV_FILES = ["requirements.txt", "requirements-dev.txt", "pyproject.toml", "setup.py", "setup.cfg",
             "environment.yml", "environment.yaml", "uv.lock", "poetry.lock", "Pipfile", "renv.lock",
             "DESCRIPTION", "Project.toml", "Dockerfile", "Makefile", "Snakefile", "justfile", ".python-version"]
PLAN_RE = re.compile(r"(plan|roadmap|todo|tasks|milestones?|goals?|proposal|brief|scope)", re.I)
PROGRESS_RE = re.compile(r"(progress|status|changelog|journal|lab[_-]?notes?|log|handoff|notes?)", re.I)


def run(cmd, cwd):
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.endswith(".egg-info")]
        for f in files:
            p = os.path.join(d, f)
            yield os.path.relpath(p, root), p


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def git_facts(root):
    if run(["git", "rev-parse", "--is-inside-work-tree"], root) != "true":
        return {"is_repo": False}, set()
    g = {"is_repo": True}
    g["branch"] = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], root)
    g["head"] = run(["git", "log", "-1", "--format=%h %ad %s", "--date=short"], root)
    g["commit_count"] = int(run(["git", "rev-list", "--count", "HEAD"], root) or 0)
    g["first_commit"] = (run(["git", "log", "--reverse", "--format=%ad", "--date=short"], root) or "").split("\n")[0] or None
    g["authors"] = sorted(set((run(["git", "log", "--format=%an"], root) or "").splitlines()))
    g["remotes"] = sorted(set((run(["git", "remote", "-v"], root) or "").split("\n")) - {""})
    g["upstream"] = run(["git", "rev-parse", "--abbrev-ref", "@{u}"], root)
    if g["upstream"]:
        ahead = run(["git", "rev-list", "--count", "@{u}..HEAD"], root)
        behind = run(["git", "rev-list", "--count", "HEAD..@{u}"], root)
        g["unpushed_commits"], g["behind_upstream"] = int(ahead or 0), int(behind or 0)
    g["branches"] = (run(["git", "branch", "-a", "--format=%(refname:short)"], root) or "").splitlines()
    g["tags"] = (run(["git", "tag", "--sort=-creatordate"], root) or "").splitlines()
    status = (run(["git", "status", "--porcelain"], root) or "").splitlines()
    g["uncommitted"] = [s for s in status if not s.startswith("??")]
    g["untracked"] = [s[3:] for s in status if s.startswith("??")]
    g["stashes"] = len((run(["git", "stash", "list"], root) or "").splitlines())
    g["recent_commits"] = (run(["git", "log", "-30", "--format=%h %ad %s", "--date=short"], root) or "").splitlines()
    tracked = (run(["git", "ls-files"], root) or "").splitlines()
    g["tracked_file_count"] = len(tracked)
    big = []
    for f in tracked:
        p = os.path.join(root, f)
        if os.path.isfile(p) and os.path.getsize(p) > BIG_TRACKED:
            big.append(f"{f} ({human(os.path.getsize(p))})")
    g["large_tracked_files"] = big
    g["secret_like_tracked_files"] = [f for f in tracked if SECRET_NAMES.search(f)]
    return g, set(tracked)


def text_hits(root, files, pattern, limit=40):
    hits = []
    for rel, p in files:
        try:
            if os.path.getsize(p) > 2 * 1024 * 1024:
                continue
            with open(p, encoding="utf-8", errors="ignore") as fh:
                for i, line in enumerate(fh, 1):
                    m = pattern.search(line)
                    if m:
                        # never echo a secret's value: report location and a masked match only
                        hit = m.group(0)
                        hits.append({"file": rel, "line": i, "match": hit[:6] + "…" if pattern is SECRET_TEXT else hit})
                        if len(hits) >= limit:
                            return hits
        except OSError:
            pass
    return hits


def project_log_facts(root):
    entries_dir = os.path.join(root, "project-log", "entries")
    if not os.path.isdir(entries_dir):
        return None
    loops, resolved, types = {}, set(), {}
    for f in sorted(os.listdir(entries_dir)):
        if not f.endswith(".md"):
            continue
        text = open(os.path.join(entries_dir, f), encoding="utf-8", errors="ignore").read()
        fm = text.split("---", 2)[1] if text.startswith("---") else ""
        eid = f[:-3]
        typ = (re.search(r'^type:\s*"?(\w+)"?', fm, re.M) or [None, "?"])[1]
        title = (re.search(r'^title:\s*"?(.*?)"?\s*$', fm, re.M) or [None, ""])[1]
        types[typ] = types.get(typ, 0) + 1
        for block in re.findall(r"resolves:\s*(\[[^\]]*\]|(?:\n\s+-\s*.+)+)", fm):
            resolved.update(re.findall(r"\w[\w:.\-]*", block))
        closed = re.search(r'^status:\s*"?(done|closed|resolved|dropped|wontfix)"?', fm, re.M | re.I)
        if typ in {"followup", "blocker", "question", "plan"} and not closed:
            loops[eid] = {"type": typ, "title": title}
    open_loops = [dict(id=k, **v) for k, v in loops.items() if k not in resolved]
    return {"entry_counts": types, "open_loops": open_loops,
            "has_report": os.path.isfile(os.path.join(root, "project-log", "report", "project-log.html"))}


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    files = list(walk(root))
    out = {"root": root, "scanned_at": datetime.now().isoformat(timespec="minutes")}
    out["git"], tracked = git_facts(root)

    top = os.listdir(root)
    out["key_files"] = {k: [f for f in top if re.match(rx, f, re.I)] for k, rx in KEY_FILES.items()}
    out["env_files"] = [f for f in ENV_FILES if os.path.exists(os.path.join(root, f))]
    out["tests"] = sorted({os.path.dirname(r) or "." for r, _ in files
                           if re.match(r"(test_.*|.*_test)\.py$|.*\.test\.\w+$", os.path.basename(r))})

    docs = []
    for rel, p in files:
        if os.path.splitext(rel)[1].lower() in DOC_EXT and not rel.startswith("project-log/entries/"):
            try:
                lines = sum(1 for _ in open(p, encoding="utf-8", errors="ignore")) if rel.endswith((".md", ".txt", ".rst", ".org")) else None
            except OSError:
                lines = None
            last = run(["git", "log", "-1", "--format=%ad", "--date=short", "--", rel], root) if rel in tracked else None
            name = os.path.basename(rel)
            role = "plan" if PLAN_RE.search(name) else "progress" if PROGRESS_RE.search(name) else "other"
            docs.append({"path": rel, "lines": lines, "last_commit": last or ("untracked" if out["git"].get("is_repo") else None),
                         "modified": datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d"), "role_guess": role})
    out["docs"] = sorted(docs, key=lambda d: d["path"])

    code = [(r, p) for r, p in files if os.path.splitext(r)[1] in CODE_EXT]
    out["code_file_count"] = len([r for r, _ in code if not r.endswith((".json", ".yaml", ".yml", ".toml", ".cfg", ".ini"))])
    out["notebooks"] = [r for r, _ in code if r.endswith(".ipynb")]
    out["hardcoded_absolute_paths"] = text_hits(root, code, ABS_PATH)
    scan = [(r, p) for r, p in files if (r in tracked or not tracked) and os.path.splitext(r)[1] in CODE_EXT | {".env", ".md", ".txt", ""}]
    out["possible_secrets"] = text_hits(root, scan, SECRET_TEXT, limit=20)

    data_dirs = []
    for d in sorted(x for x in top if os.path.isdir(os.path.join(root, x)) and x not in SKIP_DIRS):
        if re.search(r"(data|results?|outputs?|figures?|figs|plots|runs|logs|checkpoints|models)", d, re.I):
            size, n, n_tracked = 0, 0, 0
            for rel, p in walk(os.path.join(root, d)):
                size += os.path.getsize(p)
                n += 1
                n_tracked += os.path.join(d, rel) in tracked
            ignored = run(["git", "check-ignore", "-q", d], root) is not None
            data_dirs.append({"dir": d, "files": n, "size": human(size), "tracked_files": n_tracked, "gitignored": ignored})
    out["data_and_output_dirs"] = data_dirs
    out["project_log"] = project_log_facts(root)
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
