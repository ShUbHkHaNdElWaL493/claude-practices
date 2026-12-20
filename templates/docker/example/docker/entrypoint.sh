#!/bin/sh
# Container entrypoint. `healthcheck` is used by tests/container_smoke.sh and the compose healthcheck.
set -eu
case "${1:-serve}" in
  healthcheck)
    echo "ok"
    ;;
  serve)
    echo "{{PROJECT}} container started; replace this with the real app command"
    exec sleep infinity
    ;;
  *)
    exec "$@"
    ;;
esac
