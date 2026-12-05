#!/usr/bin/env bash
set -euo pipefail
image=${1:?immutable image reference required}
bash checks/promotion.sh "$image" "$image"
expected=$'Accepted revision 1: Hold for office review\nAccepted revision 2: Ready to book'
actual=$(docker run --rm --pull=always "$image")
if [[ "$actual" != "$expected" ]]; then
  printf 'Quote policy check failed. Observed:\n%s\n' "$actual" >&2
  exit 1
fi
printf '%s\n' "$actual"
