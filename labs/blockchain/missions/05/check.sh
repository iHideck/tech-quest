#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/word" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
rpc=http://127.0.0.1:8545
cast block-number --rpc-url "$rpc" >/dev/null 2>&1 || fail "anvil が動いていません。lab reset $MISSION_ID で起こし直します"

board="$(cat "$secret/board")"
message="$(cast call "$board" "message()(string)" --rpc-url "$rpc")"
message="${message#\"}"
message="${message%\"}"
[ -n "$message" ] || fail "掲示板に、まだ何も書かれていません。cast send で write を呼びます"
[ "$message" = "$(cat "$secret/word")" ] || fail "掲示板の文字が「$message」です。order.txt の合言葉を、そのまま書きます"

author="$(cast call "$board" "author()(address)" --rpc-url "$rpc")"
expected="$(cat "$secret/author")"
[ "${author,,}" = "${expected,,}" ] || fail "書き込んだのは $author です。order.txt のアカウントの秘密鍵を、anvil.log で探して使います"
ok "アカウント $expected から、合言葉を掲示板に刻みました"
