#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

export PYTHONPATH="$LABS_DIR/blockchain"
cd "$WORK_DIR"
for n in 1 2 3; do
  curl -s "http://127.0.0.1:800$n/chain" -o "node$n.json"
done
python3 -m minichain add node1.json "合言葉 $(cat passphrase.txt)"
curl -s -X POST --data-binary @node1.json http://127.0.0.1:8001/chain
