#!/usr/bin/env python3
"""Print the repo's folder tree for the wrap-up's "Project structure" section.

    python3 tree.py [repo_root] [--depth 3] [--max-files 8]

Standard library only. Folders git ignores are shown once, marked "(not in git)", without
their contents; long file lists are collapsed to "… N more files". Add a short `# comment`
to the lines that matter before pasting it into WRAP-UP.md.
"""
import argparse
import os
import subprocess

SKIP = {".git", "__pycache__", ".ipynb_checkpoints", ".mypy_cache", ".pytest_cache", ".tox", ".DS_Store",
        ".idea", ".vscode", "node_modules"}
VENVS = {".venv", "venv", "env"}


def ignored(root, rel):
    r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=root, capture_output=True)
    return r.returncode == 0


def size_of(path):
    total, n = 0, 0
    for d, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(d, f))
                n += 1
            except OSError:
                pass
    for unit in ("B", "KB", "MB", "GB"):
        if total < 1024:
            return f"{n} file{'s' * (n != 1)}", f"{total:.0f} {unit}"
        total /= 1024
    return f"{n} files", f"{total:.1f} TB"


def tree(root, rel, prefix, depth, a, is_repo, out):
    path = os.path.join(root, rel)
    names = sorted(os.listdir(path), key=lambda s: (not os.path.isdir(os.path.join(path, s)), s.lower()))
    names = [n for n in names if n not in SKIP | VENVS and not n.endswith(".egg-info")]
    dirs = [n for n in names if os.path.isdir(os.path.join(path, n))]
    files = [n for n in names if n not in dirs]
    keep = files if depth == 1 or len(files) <= a.max_files + 1 else files[:a.max_files]  # top level: show all
    shown, hidden = dirs + keep, len(files) - len(keep)
    for i, n in enumerate(shown):
        last = i == len(shown) - 1 and not hidden
        child = os.path.join(rel, n) if rel else n
        branch = "└── " if last else "├── "
        if n in dirs:
            if is_repo and ignored(root, child + "/"):
                cnt, sz = size_of(os.path.join(root, child))
                out.append(f"{prefix}{branch}{n}/  (not in git; {cnt}, {sz})")
            elif depth >= a.depth:
                cnt, sz = size_of(os.path.join(root, child))
                out.append(f"{prefix}{branch}{n}/  ({cnt}, {sz})")
            else:
                out.append(f"{prefix}{branch}{n}/")
                tree(root, child, prefix + ("    " if last else "│   "), depth + 1, a, is_repo, out)
        else:
            out.append(f"{prefix}{branch}{n}")
    if hidden:
        out.append(f"{prefix}└── … {hidden} more files")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--max-files", type=int, default=8)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    is_repo = subprocess.run(["git", "rev-parse"], cwd=root, capture_output=True).returncode == 0
    out = [os.path.basename(root) + "/"]
    tree(root, "", "", 1, a, is_repo, out)
    print("\n".join(out))


if __name__ == "__main__":
    main()
