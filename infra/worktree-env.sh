#!/usr/bin/env bash
# Gives a worktree its own database and ports, so several can run the checks at once.
# The main checkout keeps the usual ones and needs no file.
set -euo pipefail
[ -f .env ] && exit 0
[ "$(git rev-parse --path-format=absolute --git-dir)" = \
  "$(git rev-parse --path-format=absolute --git-common-dir)" ] && exit 0

# By another worktree, even a stopped one, or by any other program.
taken() {
  git worktree list --porcelain | sed -n 's/^worktree //p' |
    while read -r dir; do cat "$dir/.env" 2>/dev/null || true; done |
    grep -x "WORKTREE=$1" >/dev/null && return 0
  local base
  for base in 20000 21000 22000 23000 24000; do
    (: <"/dev/tcp/127.0.0.1/$((base + $1))") 2>/dev/null && return 0
  done
  return 1
}
n=1
while taken "$n"; do n=$((n + 1)); done

cat >.env <<END
WORKTREE=$n
COMPOSE_PROJECT_NAME=order-agent-$n
DB_PORT=$((20000 + n))
API_PORT=$((21000 + n))
WEB_PORT=$((22000 + n))
E2E_API_PORT=$((23000 + n))
E2E_WEB_PORT=$((24000 + n))
END

# The Clerk keys of the main checkout, with this worktree's database.
main=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
for file in apps/api/.env apps/web/.env; do
  if [ ! -f "$file" ] && [ -f "$main/$file" ]; then
    sed "s/:5434/:$((20000 + n))/" "$main/$file" >"$file"
  fi
done
echo "This worktree uses http://localhost:$((22000 + n)) and Postgres on port $((20000 + n))."
