#!/usr/bin/env bash
# 20 個のブロックの台帳を作り、どこか 1 つの取引を書きかえる。書きかえたブロックのハッシュは計算し直すが、
# 後ろのブロックは作り直さない（だから、つながりが切れるのは 1 つ後ろになる）
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"

PYTHONPATH="$LABS_DIR/blockchain" python3 - "$WORK_DIR/ledger.json" "$secret/answer" <<'PY'
import random
import sys
from dataclasses import replace
from pathlib import Path

from minichain import chain as mc

names = ["alice", "bob", "carol", "dave", "erin", "frank"]
ledger, _ = mc.new_chain(0)
for _ in range(19):
    payments = []
    for _ in range(random.randint(1, 3)):
        sender, receiver = random.sample(names, 2)
        payments.append(f"{sender} -> {receiver} {random.randint(1, 50)}")
    ledger, _ = mc.append(ledger, payments)

target = random.randint(3, 17)
block = ledger.blocks[target]
data = list(block.data)
spot = random.randrange(len(data))
who, amount = data[spot].rsplit(" ", 1)
data[spot] = f"{who} {random.choice([n for n in range(1, 51) if n != int(amount)])}"
blocks = list(ledger.blocks)
blocks[target] = replace(block, data=tuple(data))
ledger, _ = mc.rehash(replace(ledger, blocks=tuple(blocks)), target, to_end=False)
mc.save(ledger, Path(sys.argv[1]))
Path(sys.argv[2]).write_text(f"{target}\n")
PY
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
