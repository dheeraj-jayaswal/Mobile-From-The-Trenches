#!/usr/bin/env bash
# Run every offline lab script (vulnerable_* + fixed_*) across all labs.
# Pure Python 3 stdlib — no device, no emulator, no network, no deps.
# Reports PASS/FAIL per script; exits non-zero if any script fails.
#
# Notes:
#  - A lab dir containing a .skip_run_all marker is skipped (e.g. scripts needing a device/deps).
#  - insecure-storage/ ships BOTH an offline Python stand-in (run here) AND the native Kotlin/Swift
#    flagship samples (run on a device/emulator per its README).
#  - Optional real-tool files are named *_optional.py and are NOT matched by the vulnerable_*/fixed_*
#    glob, so they are excluded here (run them manually — see labs/README).
set -u

cd "$(dirname "$0")" || exit 2
root="$(pwd)"
pass=0; fail=0; skipped_dirs=0; ran=0
failed_list=()

for dir in */; do
  dir="${dir%/}"
  [ -d "$dir" ] || continue
  if [ -f "$dir/.skip_run_all" ]; then
    echo "SKIP  $dir/ (.skip_run_all)"
    skipped_dirs=$((skipped_dirs+1))
    continue
  fi
  # collect offline scripts in this lab
  shopt -s nullglob
  scripts=( "$dir"/vulnerable_*.py "$dir"/fixed_*.py )
  shopt -u nullglob
  [ ${#scripts[@]} -eq 0 ] && continue
  for s in "${scripts[@]}"; do
    base="$(basename "$s")"
    # run from INSIDE the lab dir so relative paths behave; -I = isolated (ignore cwd/env imports)
    if ( cd "$dir" && python3 -I "$base" >/dev/null 2>/tmp/_lab_err ); then
      echo "PASS  $s"
      pass=$((pass+1))
    else
      echo "FAIL  $s"
      sed 's/^/        /' /tmp/_lab_err
      fail=$((fail+1)); failed_list+=("$s")
    fi
    ran=$((ran+1))
  done
done

echo "------------------------------------------------------------"
echo "ran $ran script(s); PASS=$pass FAIL=$fail; skipped dirs=$skipped_dirs"
echo "(insecure-storage/ also ships native Kotlin/Swift samples — run those on-device per its README)"
if [ "$fail" -ne 0 ]; then
  printf 'FAILED:\n'; printf '  - %s\n' "${failed_list[@]}"
  exit 1
fi
echo "ALL OFFLINE LABS OK"
