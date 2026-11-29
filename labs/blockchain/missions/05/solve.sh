#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
board=$(sed -n 's/^掲示板: //p' order.txt)
n=$(sed -n 's/^アカウント: //p' order.txt)
word=$(sed -n 's/^合言葉: //p' order.txt)
key=$(sed -n '/Private Keys/,/Wallet/p' anvil.log | grep "^($n) " | cut -d' ' -f2)
cast send "$board" "write(string)" "$word" --private-key "$key" >/dev/null
