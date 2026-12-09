#!/usr/bin/env bash
# Verify a caller-provided trusted Lean binary and pinned author checkout.
# This script neither updates a ledger nor installs a toolchain.
set -euo pipefail

root="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "${1:?pass the pinned author checkout}" && pwd)"
bin="$(cd "${2:?pass the official Lean bin directory}" && pwd)"
out="${3:?pass a log directory}"
pin=554e0aca60b41334032a737a14f9c8daa82a2a4f
mpin=0df444a360eaa60ab8c11dca51a86af692955474
test "$(git -C "$repo" rev-parse HEAD)" = "$pin"
project="$repo/research/knuth-stolarsky/lean"
git -C "$repo" diff --quiet "$pin" -- research/knuth-stolarsky/lean
grep -qx 'leanprover/lean4:v4.33.1' "$project/lean-toolchain"
python3 - "$project/lake-manifest.json" "$mpin" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]))
row=next(x for x in m["packages"] if x["name"]=="mathlib")
if row["rev"]!=sys.argv[2]:
    raise SystemExit("Mathlib mismatch")
PY
mkdir -p "$out"
out="$(cd "$out" && pwd)"
"$bin/lean" --version | tee "$out/toolchain.log" | grep -q '^Lean (version 4\.33\.1,'
printf '%s\n' "$pin" > "$out/source-commit.txt"
export PATH="$bin:$PATH" LEAN_NUM_THREADS="${LEAN_NUM_THREADS:-1}"
cd "$project"

mapfile -t libs < <(grep -h '^import Mathlib' ./*.lean | cut -d' ' -f2 | sort -u)
"$bin/lake" exe cache get "${libs[@]}" > "$out/mathlib-cache.log" 2>&1
# Compile the two expensive finite calculations separately.
"$bin/lake" build Scalar > "$out/serialized-scalar.log" 2>&1
"$bin/lake" build Layouts > "$out/serialized-layouts.log" 2>&1
"$bin/lake" build StarInterval > "$out/serialized-star.log" 2>&1
"$bin/lake" env lean "$root/XilonStarBridge.lean" > "$out/star-bridge.log" 2>&1
"$bin/lake" env leanchecker --fresh StarInterval > "$out/star-kernel-replay.log" 2>&1
"$bin/lake" build > "$out/build.log" 2>&1
"$bin/lake" env lean Audit.lean > "$out/axioms.log" 2>&1
"$bin/lake" env lean "$root/XilonNineBridge.lean" > "$out/nine-bridge.log" 2>&1
"$bin/lake" env leanchecker --fresh KnuthStolarsky > "$out/kernel-replay.log" 2>&1
printf '%s\n' "all replay commands returned success" > "$out/result.txt"
