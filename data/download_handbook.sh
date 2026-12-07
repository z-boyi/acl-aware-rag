#!/usr/bin/env bash
# Download the selected departments of the GitLab Handbook (latest commit only, selected folders only)
set -euo pipefail

DEST="data/raw/handbook"
REPO="https://gitlab.com/gitlab-com/content-sites/handbook.git"

if [ ! -d "$DEST/.git" ]; then
  git clone --depth 1 --filter=blob:none --sparse "$REPO" "$DEST"
fi

git -C "$DEST" sparse-checkout set \
  content/handbook/company \
  content/handbook/communication \
  content/handbook/people-group \
  content/handbook/people-policies \
  content/handbook/total-rewards \
  content/handbook/finance \
  content/handbook/legal \
  content/handbook/security \
  content/handbook/engineering/development \
  content/handbook/engineering/workflow

git -C "$DEST" rev-parse HEAD > data/handbook_commit.txt
echo "commit: $(cat data/handbook_commit.txt)"
echo "markdown files: $(find "$DEST/content/handbook" -name '*.md' | wc -l)"