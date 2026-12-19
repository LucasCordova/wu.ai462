#!/usr/bin/env bash
# Point every Canvas page link at the real course. Page links are written as
# /courses/COURSE_ID/pages/<slug>; this swaps COURSE_ID for the number in the course URL.
# Usage: tools/set-canvas-course-id.sh 12345
set -euo pipefail
ID="$1"
[[ "$ID" =~ ^[0-9]+$ ]] || { echo "Course id must be a number (from https://willamette.instructure.com/courses/<id>)"; exit 1; }
cd "$(dirname "$0")/.."
FILES=$(grep -rlI --include='*.html' '/courses/COURSE_ID/' . || true)
for f in $FILES; do perl -pi -e "s#/courses/COURSE_ID/#/courses/$ID/#g" "$f"; done
python3 - "$ID" <<'PY'
import json, sys
p = "course.json"; c = json.load(open(p)); c["canvas_course_id"] = sys.argv[1]
open(p, "w").write(json.dumps(c, indent=2) + "\n")
PY
echo "Updated: $FILES"
