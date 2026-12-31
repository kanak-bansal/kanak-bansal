#!/usr/bin/env bash
# Commit generated files, if any changed, and push. Used by the workflows.
set -euo pipefail

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add README.md assets/generated

if git diff --cached --quiet; then
  echo "Nothing changed."
  exit 0
fi

git commit -m "$1"
for attempt in 1 2 3; do
  git push && exit 0
  echo "Push rejected, rebasing (attempt $attempt)."
  git pull --rebase
done
echo "::error::Could not push after 3 attempts."
exit 1
