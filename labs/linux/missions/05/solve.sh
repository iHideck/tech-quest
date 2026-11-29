#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >backup.sh <<'EOF'
#!/bin/bash
# バックアップ係。使い方: ./backup.sh <まとめるフォルダ> <置き場>
if [ $# -ne 2 ]; then
  echo "使い方: ./backup.sh <まとめるフォルダ> <置き場>" >&2
  exit 1
fi
src="$1"
dest="$2"
if [ ! -d "$src" ]; then
  echo "まとめるフォルダ $src が見つかりません" >&2
  exit 1
fi

mkdir -p "$dest"
name=$(basename "$src")
now=$(date +%Y%m%d-%H%M%S)
tar -czf "$dest/$name-$now.tar.gz" -C "$(dirname "$src")" "$name"
echo "$dest/$name-$now.tar.gz を作りました"

find "$dest" -name "$name-*.tar.gz" | sort | head -n -3 | xargs -r rm
EOF
chmod +x backup.sh
