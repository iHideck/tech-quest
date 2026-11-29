#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
for lr in 0.0001 0.0003 0.001 0.003 0.01 0.03 0.1 0.3 1 3 10; do
  sed -i "s/^learning_rate = .*/learning_rate = $lr/" config.toml
  echo "$lr $(python3 train.py --quiet)"
done | tee results.txt
best=$(sort -g -k 2 results.txt | head -n 1 | cut -d ' ' -f 1)
sed -i "s/^learning_rate = .*/learning_rate = $best/" config.toml
python3 train.py
