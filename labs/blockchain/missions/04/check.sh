#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/word"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
[ -f "$WORK_DIR/chain.json" ] || fail "chain.json がありません。lab reset $MISSION_ID でやり直してください"

if ! reason="$(PYTHONPATH="$LABS_DIR/blockchain" python3 - "$WORK_DIR/chain.json" "$MISSION_DIR/chain.json" "$(cat "$secret")" <<'PY'
import sys
from pathlib import Path

from minichain import chain as mc


def stop(message: str) -> None:
    print(message)
    sys.exit(1)


try:
    got = mc.load(Path(sys.argv[1]))
except ValueError as error:
    stop(f"chain.json を読めません。{error}")
start = mc.load(Path(sys.argv[2]))
word = sys.argv[3]
if got.difficulty != start.difficulty:
    stop(f"難しさが {got.difficulty} になっています。difficulty は {start.difficulty} のままにします")
if [b.hash for b in got.blocks[: len(start.blocks)]] != [b.hash for b in start.blocks]:
    stop("はじめからあった #0〜#2 が変わっています。lab reset でやり直してください")
for i, reason in enumerate(mc.problems(got)):
    if reason:
        stop(f"#{i} {reason}")
added = got.blocks[len(start.blocks) :]
if not added:
    stop("ブロックが増えていません。python3 -m minichain add で掘ってつなぎます")
if not any(word in item for block in added for item in block.data):
    stop("足したブロックに、passphrase.txt の合言葉が入っていません")
PY
)"; then
  fail "$reason"
fi
ok "合言葉のブロックを、難しさ 6 で掘り当てました"
