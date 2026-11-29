#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/word" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
received="$WORK_DIR/received.txt"
[ -f "$received" ] || fail "received.txt がありません。nc -l <ポート> | tee received.txt のように、届いたものをファイルに書きましょう"
[ -s "$received" ] || fail "received.txt が空です。ノックされているポートで待ち受けているかを、tcpdump で確かめましょう"
grep -qxF "$(cat "$secret/word")" "$received" ||
  fail "received.txt の中身が、visitor の合言葉とちがいます。house で待ち受けて、届いたものをそのまま保存しましょう"
ok "visitor の合言葉を受け取りました: $(cat "$received")"
