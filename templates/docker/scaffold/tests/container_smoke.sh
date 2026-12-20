#!/usr/bin/env bash
# Smoke test: the image builds, runs as non-root, and passes its healthcheck command.
set -euo pipefail
cd "$(dirname "$0")/.."
image="{{PROJECT}}:smoke-test"
fail() { echo "FAIL: $*" >&2; exit 1; }

docker build --quiet -t "$image" . >/dev/null || fail "docker build"
trap 'docker image rm -f "$image" >/dev/null 2>&1 || true' EXIT

out=$(docker run --rm "$image" healthcheck) || fail "container exited non-zero"
[ "$out" = "ok" ] || fail "healthcheck printed '$out', expected 'ok'"

uid=$(docker run --rm --entrypoint id "$image" -u)
[ "$uid" != "0" ] || fail "container runs as root"

echo "PASS: container smoke test"
