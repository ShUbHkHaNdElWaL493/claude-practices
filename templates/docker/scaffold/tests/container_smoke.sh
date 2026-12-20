#!/usr/bin/env bash
# Mandatory smoke test (claude_practices): the image builds, does not run as root, and (optionally)
# a smoke command prints the expected output. Project settings go in tests/container_smoke.conf:
#   SMOKE_ARGS=(healthcheck)   # arguments passed to `docker run <image>`; empty = skip the run step
#   SMOKE_EXPECT="ok"          # exact expected stdout; empty = only require exit code 0
#   DOCKERFILE="Dockerfile"    # Dockerfile to build
set -euo pipefail
cd "$(dirname "$0")/.."
SMOKE_ARGS=()
SMOKE_EXPECT=""
DOCKERFILE="Dockerfile"
# shellcheck disable=SC1091
[ -f tests/container_smoke.conf ] && source tests/container_smoke.conf

image_tag="$(printf '%s' "$(basename "$PWD")" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_.-' '-'):smoke-test"
fail() { echo "FAIL: $*" >&2; exit 1; }

docker build --quiet -f "$DOCKERFILE" -t "$image_tag" . >/dev/null || fail "docker build ($DOCKERFILE)"
trap 'docker image rm -f "$image_tag" >/dev/null 2>&1 || true' EXIT

image_user="$(docker image inspect -f '{{.Config.User}}' "$image_tag")"
case "$image_user" in
  ""|root|0|0:*|root:*) fail "image runs as root: add a non-root USER to $DOCKERFILE" ;;
esac

if [ "${#SMOKE_ARGS[@]}" -gt 0 ]; then
  smoke_output="$(docker run --rm "$image_tag" "${SMOKE_ARGS[@]}")" || fail "smoke command exited non-zero"
  if [ -n "$SMOKE_EXPECT" ] && [ "$smoke_output" != "$SMOKE_EXPECT" ]; then
    fail "smoke command printed '$smoke_output', expected '$SMOKE_EXPECT'"
  fi
fi
echo "PASS: container smoke test ($image_tag)"
