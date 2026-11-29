#!/usr/bin/env bash
# 3 つのノードを起こす。ノード 1・2 は正しい台帳を、ノード 3 は mallory が書きかえた台帳を持つ。
# 書きかえた #5・#6 は掘っていない（ナンス 0）ので、ネットワークの難しさを満たさない
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

pkill -f 'minichain node' || true
for _ in $(seq 1 50); do
  pgrep -f 'minichain node' >/dev/null || break
  sleep 0.2
done

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
openssl rand -hex 4 >"$secret/word"
export PYTHONPATH="$LABS_DIR/blockchain"

python3 - "$secret" <<'PY'
import sys
from dataclasses import replace
from pathlib import Path

from minichain import chain as mc

secret = Path(sys.argv[1])
honest, _ = mc.new_chain(5)
history = [
    ["alice -> bob 10", "carol -> mallory 50"],
    ["bob -> dave 3"],
    ["dave -> carol 2", "erin -> alice 7"],
    ["alice -> erin 4"],
]
for data in history:
    honest, _ = mc.append(honest, data)
forged = honest
honest, _ = mc.append(honest, ["mallory -> alice 50"])

for data in (["mallory -> eve 50"], ["eve -> mallory 50"]):
    block, _ = mc.mine_block(len(forged.blocks), forged.last.hash, data, 0)
    forged = replace(forged, blocks=(*forged.blocks, block))
assert not mc.is_valid(forged), "書きかえた台帳が、たまたま難しさを満たしてしまった"

for name, chain in (("node1", honest), ("node2", honest), ("node3", forged)):
    mc.save(chain, secret / f"{name}.json")
(secret / "honest").write_text(honest.last.hash + "\n")
PY

install -d -o "$LAB_USER" -g "$LAB_USER" "$WORK_DIR/logs"
for n in 1 2 3; do
  peers=()
  for m in 1 2 3; do
    [ "$m" = "$n" ] || peers+=(--peer "http://127.0.0.1:800$m")
  done
  # lab が setup.sh の終わりを待てるよう、別のセッションで起こし、出力をファイルに向ける
  setsid python3 -m minichain node --port "800$n" --chain "$secret/node$n.json" --name "ノード $n" "${peers[@]}" \
    >"$WORK_DIR/logs/node$n.log" 2>&1 </dev/null &
done
for n in 1 2 3; do
  for _ in $(seq 1 50); do
    curl -sf "http://127.0.0.1:800$n/" >/dev/null && break
    sleep 0.2
  done
  curl -sf "http://127.0.0.1:800$n/" >/dev/null
done

cp "$secret/word" "$WORK_DIR/passphrase.txt"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
echo "ノードを 3 つ起こしました（http://127.0.0.1:8001・8002・8003）"
