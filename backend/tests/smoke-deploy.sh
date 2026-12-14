#!/usr/bin/env bash
set -Eeuo pipefail

deploy=$(cd "$(dirname "${BASH_SOURCE[0]}")/../scripts" && pwd)/deploy-vps.sh
scratch=$(cd "${TMPDIR:-/tmp}" && pwd -P)
workspace=$(mktemp -d "$scratch/agropilot-deploy.XXXXXXXX")
project="agropilot-deploy-test-${workspace##*.}"
project=${project,,}
root="$workspace/deployment"
fixtures="$workspace/fixtures"
mkdir -p "$fixtures"

cleanup() {
  docker compose -p "$project" --env-file "$fixtures/.env" -f "$fixtures/docker-compose.yml" down --remove-orphans
  if [[ "${workspace%/*}" == "$scratch" && "${workspace##*/}" == agropilot-deploy.* ]]; then
    rm -rf -- "$workspace"
  fi
}
trap cleanup EXIT

cat >"$fixtures/docker-compose.yml" <<'YAML'
services:
  web:
    image: alpine:3.21
    environment:
      SMOKE_REVISION: ${SMOKE_REVISION}
    command: ["sleep", "infinity"]
    healthcheck:
      test: ["CMD-SHELL", "test \"$$SMOKE_REVISION\" != broken"]
      interval: 1s
      timeout: 1s
      retries: 1
YAML

deploy_fixture() {
  local revision=$1
  printf 'SMOKE_REVISION=%s\n' "$revision" >"$fixtures/.env"
  tar -czf - -C "$fixtures" . | bash "$deploy" "$root" "$revision" "$project"
}

assert_revision() {
  local active
  active=$(readlink -f "$root/current")
  [[ "${active##*/}" == "$1".* ]]
  [[ $(docker compose -p "$project" --env-file "$active/.env" -f "$active/docker-compose.yml" \
    exec -T web printenv SMOKE_REVISION) == "$1" ]]
}

docker pull alpine:3.21 >/dev/null
export DEPLOY_WAIT_TIMEOUT=30
deploy_fixture first
assert_revision first
first=$(basename "$(readlink -f "$root/current")")
deploy_fixture second
assert_revision second
SECONDS=0
if deploy_fixture broken; then
  echo "An unhealthy release was accepted" >&2
  exit 1
fi
assert_revision second
printf 'Automatic rollback verified in %s seconds\n' "$SECONDS"

SECONDS=0
bash "$deploy" "$root" "$first" "$project" rollback
assert_revision first
printf 'Manual rollback verified in %s seconds\n' "$SECONDS"
