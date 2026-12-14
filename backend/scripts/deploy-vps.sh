#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

root=$1
revision=$2
project=$3
action=${4:-deploy}
wait_timeout=${DEPLOY_WAIT_TIMEOUT:-300}
[[ "$revision" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]
[[ "$project" =~ ^[a-z0-9][a-z0-9_-]*$ ]]
[[ "$wait_timeout" =~ ^[1-9][0-9]{0,3}$ ]]

mkdir -p "$root/releases"
root=$(cd "$root" && pwd -P)
releases=$(cd "$root/releases" && pwd -P)
exec 9>"$root/deploy.lock"
flock -n 9
previous=
if [[ -L "$root/current" ]]; then
  previous=$(readlink -f "$root/current")
  [[ "${previous%/*}" == "$releases" && -f "$previous/docker-compose.yml" ]]
elif [[ -e "$root/current" ]]; then
  echo "Expected current to be a release symlink" >&2
  exit 1
fi

compose() {
  local directory=$1
  shift
  BACKEND_RELEASE_TAG=${directory##*/} docker compose --project-name "$project" --env-file "$directory/.env" \
    -f "$directory/docker-compose.yml" "$@"
}

activate() {
  local link="$root/.current.$$"
  ln -s "$release" "$link" || return 1
  if ! mv -Tf "$link" "$root/current"; then
    rm -f -- "$link"
    return 1
  fi
}

case "$action" in
  deploy)
    release=$(mktemp -d "$releases/$revision.XXXXXXXX")
    tar -xzf - -C "$release"
    chmod 600 "$release/.env"
    ;;
  rollback)
    release=$(cd "$releases/$revision" && pwd -P)
    [[ "${release%/*}" == "$releases" ]]
    ;;
  *)
    echo "Expected deploy or rollback" >&2
    exit 2
    ;;
esac

compose "$release" config --quiet
if [[ "$action" == deploy ]]; then
  compose "$release" build
fi
if ! compose "$release" up --no-build --wait --wait-timeout "$wait_timeout" || ! activate; then
  compose "$release" ps || true
  if [[ -n "$previous" && "$previous" != "$release" ]]; then
    compose "$previous" up --no-build --remove-orphans --wait --wait-timeout "$wait_timeout"
    echo "Previous release restored"
  fi
  exit 1
fi
printf 'Active release: %s\n' "${release##*/}"
compose "$release" ps
