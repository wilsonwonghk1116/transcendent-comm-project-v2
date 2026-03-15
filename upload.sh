#!/usr/bin/env bash
# upload.sh — Upload your entire local project to:
#   https://github.com/wilsonwonghk1116/transcendent-comm-project-v2
#
# Usage:
#   1. Copy this file into the ROOT of your local project folder.
#   2. Open a terminal and cd into that folder.
#   3. Run:  bash upload.sh
# ---------------------------------------------------------------------------

set -euo pipefail

REMOTE_URL="https://github.com/wilsonwonghk1116/transcendent-comm-project-v2.git"
BRANCH="main"
COMMIT_MSG="Initial upload: add entire project"

echo "========================================"
echo " Project Upload Helper"
echo "========================================"
echo ""

# ── 1. Initialise git if needed ───────────────────────────────────────────
if [ ! -d ".git" ]; then
  echo "▶ Initialising git repository..."
  git init
  echo ""
fi

# ── 2. Set/update remote ──────────────────────────────────────────────────
if git remote get-url origin &>/dev/null; then
  echo "▶ Updating remote 'origin' to $REMOTE_URL"
  git remote set-url origin "$REMOTE_URL"
else
  echo "▶ Adding remote 'origin' → $REMOTE_URL"
  git remote add origin "$REMOTE_URL"
fi
echo ""

# ── 3. Stage all files ────────────────────────────────────────────────────
# Warn the user if there is no .gitignore so they can exclude secrets/large files.
if [ ! -f ".gitignore" ]; then
  echo "⚠  No .gitignore found."
  echo "   Before continuing, consider creating a .gitignore to exclude"
  echo "   sensitive files (e.g. .env, credentials) and large binaries."
  echo ""
  read -r -p "   Continue and stage all files? [y/N] " CONFIRM
  case "$CONFIRM" in
    [yY][eE][sS]|[yY]) ;;
    *) echo "Aborted. Create a .gitignore and re-run the script."; exit 1 ;;
  esac
  echo ""
fi

echo "▶ Staging all files (git add .)..."
git add .
echo ""

# ── 4. Commit ─────────────────────────────────────────────────────────────
if git diff --cached --quiet; then
  echo "ℹ  Nothing new to commit — all files are already up to date."
else
  echo "▶ Creating commit: \"$COMMIT_MSG\""
  git commit -m "$COMMIT_MSG"
  echo ""
fi

# ── 5. Push ───────────────────────────────────────────────────────────────
echo "▶ Pushing to GitHub (branch: $BRANCH)..."
if ! git push -u origin "$BRANCH"; then
  echo ""
  echo "⚠  Push failed. The remote may have commits that are not in your local copy."
  echo "   Try pulling the latest changes first:"
  echo ""
  echo "     git pull origin $BRANCH"
  echo ""
  echo "   Resolve any conflicts, then re-run this script."
  exit 1
fi

echo ""
echo "✅ Done! Your project has been uploaded to:"
echo "   https://github.com/wilsonwonghk1116/transcendent-comm-project-v2"
