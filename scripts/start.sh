#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
if [ ! -e .env ]; then
  (umask 077; set -C; python3 -c 'import secrets; print("POSTGRES_PASSWORD="+secrets.token_hex(32))' > .env)
fi
if [ "${1:-}" = "--build" ] || ! docker image inspect usi-platform:local >/dev/null 2>&1; then
  docker compose build migrate
fi
docker compose up -d --no-build --wait --wait-timeout 180
