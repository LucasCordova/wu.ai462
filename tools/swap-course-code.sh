#!/usr/bin/env bash
# Rename the course code across every text file in the repo, then regenerate the images.
# Usage: tools/swap-course-code.sh "AI 462" "NEW 123"
set -euo pipefail
OLD="$1"; NEW="$2"
OLD_SLUG=$(echo "$OLD" | tr -d ' ' | tr '[:upper:]' '[:lower:]')
NEW_SLUG=$(echo "$NEW" | tr -d ' ' | tr '[:upper:]' '[:lower:]')
cd "$(dirname "$0")/.."
FILES=$(grep -rlI --exclude-dir=.git -e "$OLD" -e "$OLD_SLUG" . | grep -v 'swap-course-code.sh' || true)
for f in $FILES; do
  # keep the repository name (wu.ai462) intact; only the course code and slug change
  perl -pi -e "s/\Q$OLD\E/$NEW/g; s/(?<!wu\.)\b\Q$OLD_SLUG\E\b/$NEW_SLUG/g" "$f"
done
echo "Updated: $FILES"
echo "Now run: python3 course-assets/make_assets.py"
