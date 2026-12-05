#!/usr/bin/env bash
# Bangun aset satu per satu (satu proses Blender per aset). Pakai: run_assets.sh <nama|prefix> ...
# BLENDER=path/ke/blender (default D:/Blender/blender.exe). Log per aset di $DN_SCRATCH (default $TEMP/dn_scratch).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
BLENDER="${BLENDER:-/d/Blender/blender.exe}"
export DN_SCRATCH="${DN_SCRATCH:-${TEMP:-/tmp}/dn_scratch}"
mkdir -p "$DN_SCRATCH"
ALL=$("$BLENDER" --background --factory-startup --python "$HERE/dn_build.py" -- --list 2>/dev/null | sed -n 's/^DN_LIST //p' | tr -d '[]",' )
fail=0
for pat in "$@"; do
  for n in $ALL; do
    case "$n" in $pat*) ;; *) continue;; esac
    s=$(date +%s)
    "$BLENDER" --background --factory-startup --python "$HERE/dn_build.py" -- "$n" > "$DN_SCRATCH/$n.log" 2>&1
    rc=$?
    r=$(grep -m1 "^DN_RESULT" "$DN_SCRATCH/$n.log" | cut -c1-160)
    if [ $rc -ne 0 ] || [ -z "$r" ]; then echo "FAIL $n rc=$rc ($(( $(date +%s)-s ))s) log=$DN_SCRATCH/$n.log"; fail=1; grep -E "Error|Traceback|EXCEPTION" "$DN_SCRATCH/$n.log" | head -5
    else echo "OK  ($(( $(date +%s)-s ))s) ${r#DN_RESULT }"; fi
  done
done
exit $fail
