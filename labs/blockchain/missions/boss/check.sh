#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/word" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"

if ! reason="$(PYTHONPATH="$LABS_DIR/blockchain" python3 - "$(cat "$secret/word")" "$(cat "$secret/honest")" <<'PY'
import sys
import urllib.request

from minichain import chain as mc

word, honest_head = sys.argv[1], sys.argv[2]


def stop(message: str) -> None:
    print(message)
    sys.exit(1)


chains = {}
for n in (1, 2, 3):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:800{n}/chain", timeout=5) as response:
            chains[n] = mc.from_json(response.read().decode())
    except (OSError, ValueError):
        stop(f"ノード {n} が答えません。lab reset blockchain-boss で起こし直します")

texts = {n: mc.to_json(chain) for n, chain in chains.items()}
if len(set(texts.values())) > 1:
    sizes = "・".join(f"ノード {n} は {len(c.blocks)} 個" for n, c in chains.items())
    stop(f"3 つのノードの台帳が、まだそろっていません（{sizes}）")
chain = chains[1]
if chain.difficulty != 5 or not mc.is_valid(chain):
    stop("そろった台帳が正しくありません。python3 -m minichain verify で確かめます")
if len(chain.blocks) < 6 or chain.blocks[5].hash != honest_head:
    stop("#5 までが、ノード 1・2 が持っていた正しい台帳とちがいます")
if not any(word in item for block in chain.blocks[6:] for item in block.data):
    stop("正しい台帳の後ろに、passphrase.txt の合言葉を入れたブロックがありません")
PY
)"; then
  fail "$reason"
fi
ok "3 つのノードが、合言葉のブロックを含む正しい台帳にそろいました。mallory の二重支払いは失敗です"
