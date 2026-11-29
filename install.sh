#!/usr/bin/env bash
# Install or update the project-wrap-up skill into ~/.claude/skills/project-wrap-up (copies, not a symlink).
# For machines without the plugin system, e.g. a cluster. With plugins, use /plugin install instead.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)/skills/project-wrap-up"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/project-wrap-up"
case "$SRC/" in
  "$(cd "$(dirname "$DEST")" 2>/dev/null && pwd)/$(basename "$DEST")/"*)
    echo "error: this clone is inside $DEST; clone it somewhere else (e.g. ~/Projects) and run install.sh from there" >&2; exit 1;;
esac
mkdir -p "$DEST"
rsync -a --delete --exclude '__pycache__' --exclude '.DS_Store' "$SRC/" "$DEST/"
chmod +x "$DEST"/scripts/*.py
VERSION=$(grep -o '"version": *"[^"]*"' "$(dirname "$0")/.claude-plugin/plugin.json" | cut -d'"' -f4)
echo "installed project-wrap-up $VERSION -> $DEST"
command -v uv >/dev/null || python3 -c "import markdown" 2>/dev/null ||
  echo "note: neither uv nor the markdown package found; WRAP-UP.md works, but WRAP-UP.html needs uv (https://docs.astral.sh/uv/) or 'pip install --user markdown'"
