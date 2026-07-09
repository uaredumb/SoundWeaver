#!/usr/bin/env bash
# One-shot: create a public GitHub repo from this folder and push it.
# Requires the GitHub CLI (https://cli.github.com). Run from inside the SoundWeaver folder.
set -e
REPO_NAME="${1:-SoundWeaver}"
echo "Creating public repo '$REPO_NAME' and pushing..."
git init -q
git add .
git commit -q -m "SoundWeaver: 52 real UI sound effects + React/vanilla integration"
git branch -M main
# gh must be authenticated once: run 'gh auth login' first if you haven't.
gh repo create "$REPO_NAME" --public --source=. --push
echo "Done. Your repo: https://github.com/$(gh api user -q .login)/$REPO_NAME"
