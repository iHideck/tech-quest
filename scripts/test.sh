#!/usr/bin/env bash
# ミッションと教材のコマンドが、書いてあるとおりに動くかを確かめる。
# ミッション 1 つ・教材 1 ページごとに、まっさらなコンテナで流す（前の結果が次に残らないように）。
# 使い方: scripts/test.sh [コース]...   例: scripts/test.sh linux network
set -euo pipefail
cd "$(dirname "$0")/.."

courses=("$@")
if [ ${#courses[@]} -eq 0 ]; then
  courses=(linux network ai physical-ai iot blockchain)
fi

project="${COMPOSE_PROJECT_NAME:-$(basename "$PWD")}-test"
compose=(docker compose -p "$project" -f compose.yaml -f compose.test.yaml)
trap '"${compose[@]}" down -v --remove-orphans >/dev/null 2>&1 || true' EXIT

"${compose[@]}" build lab
"${compose[@]}" up -d mqtt web

failed=()
run_in_lab() {
  local label="$1"
  shift
  if ! "${compose[@]}" run --rm -T lab "$@"; then
    failed+=("$label")
  fi
}

for course in "${courses[@]}"; do
  echo "::group::$course のシェルスクリプトの検査"
  scripts=()
  while IFS= read -r -d '' file; do scripts+=("$file"); done \
    < <(find "labs/$course" -name '*.sh' -print0 2>/dev/null)
  if [ ${#scripts[@]} -gt 0 ]; then
    run_in_lab "$course の shellcheck" bash -c 'cd /workspace && shellcheck -x "$@"' _ "${scripts[@]}"
  fi
  echo "::endgroup::"

  for mission in labs/"$course"/missions/*/; do
    [ -f "$mission/mission.toml" ] || continue
    id="$course-$(basename "$mission")"
    echo "::group::ミッション $id"
    run_in_lab "ミッション $id" lab selftest "$id"
    echo "::endgroup::"
  done

  for page in docs/"$course"/*.md; do
    echo "::group::教材 $page"
    run_in_lab "教材 $page" lab doctest "/workspace/$page"
    echo "::endgroup::"
  done
done

if [ ${#failed[@]} -gt 0 ]; then
  printf '\n❌ 通らなかったもの:\n'
  printf '  - %s\n' "${failed[@]}"
  exit 1
fi
printf '\n✅ すべて通りました（%s）\n' "${courses[*]}"
