#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/evidence" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
culprit="$(cat "$secret/culprit")"
shown="${WORK_DIR/#$LAB_HOME/\~}"

answer="$WORK_DIR/answer.txt"
[ -f "$answer" ] || fail "$shown/answer.txt がありません。犯人の IP を書き込みましょう（例: echo 192.0.2.1 > answer.txt）"
ip="$(grep -oE '[0-9]+(\.[0-9]+){3}' "$answer" || true)"
[ -n "$ip" ] || fail "answer.txt に IP アドレスが見つかりません"
[ "$(wc -l <<<"$ip")" -eq 1 ] || fail "answer.txt には、IP アドレスを 1 つだけ書いてください"
if [ "$ip" != "$culprit" ]; then
  case "$ip" in
    "$(cat "$secret/watcher")")
      fail "その IP は、404 を 1 回も返されていません。大きさの欄が 404 の行まで数えていませんか。状態コードは ' 404 ' のように空白で囲んで拾います"
      ;;
    "$(cat "$secret/busiest")")
      fail "その IP は、アクセスがいちばん多いだけです。404 の行に絞ってから、IP ごとに数えましょう"
      ;;
    "$(cat "$secret/runner_up")")
      fail "おしい！その IP は 404 の数が 2 番目です。sort -rn で多い順に並べ、いちばん上を選びましょう"
      ;;
    *)
      fail "その IP は犯人ではありません。404 の行に絞ってから、IP ごとに数えましょう"
      ;;
  esac
fi
ok "犯人の IP は $culprit です"

evidence="$WORK_DIR/evidence.txt"
[ -f "$evidence" ] || fail "$shown/evidence.txt がありません。犯人の 404 の行を、> でファイルに書き出しましょう"
lines="$(grep -v '^$' "$evidence" || true)"
[ -n "$lines" ] || fail "evidence.txt が空です"
[ -z "$(sort <<<"$lines" | uniq -d)" ] || fail "evidence.txt に、同じ行が 2 回以上あります。>> ではなく > で書き直しましょう"
others="$(awk -v ip="$culprit" '$1 != ip' <<<"$lines" | wc -l)"
[ "$others" -eq 0 ] || fail "evidence.txt に、犯人ではない IP の行が $others 行まざっています。'^$culprit ' のように、行の頭と後ろの空白で IP をはさんで拾いましょう"
not_404="$(awk '$9 != 404' <<<"$lines" | wc -l)"
[ "$not_404" -eq 0 ] || fail "evidence.txt に、状態コードが 404 ではない行が $not_404 行まざっています。' 404 ' で絞りましょう"
missing="$(comm -23 <(sort "$secret/evidence") <(sort <<<"$lines") | wc -l)"
[ "$missing" -eq 0 ] || fail "犯人の 404 の行が、$missing 行足りません"
extra="$(comm -13 <(sort "$secret/evidence") <(sort <<<"$lines") | wc -l)"
[ "$extra" -eq 0 ] || fail "evidence.txt に、access.log に無い行が $extra 行あります"
ok "証拠の行を $(wc -l <"$secret/evidence") 行そろえました"
