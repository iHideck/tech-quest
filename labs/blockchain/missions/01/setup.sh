#!/usr/bin/env bash
# レシートを 30 個と、そのハッシュの一覧を作る。そのあとで 1 つだけ、大きさと時刻を変えずに書きかえる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"

cd "$WORK_DIR"
mkdir files
names=(りんご みかん ぶどう もも なし かき)
prices=(120 80 400 300 150 100)
for n in $(seq -w 1 30); do
  total=0
  {
    echo "レシート ${n}"
    for _ in 1 2; do
      i=$((RANDOM % ${#names[@]}))
      count=$((RANDOM % 9 + 1))
      echo "${names[i]} ${count} 個 $((prices[i] * count)) 円"
      total=$((total + prices[i] * count))
    done
    echo "合計 ${total} 円"
  } >"files/receipt-${n}.txt"
done
sha256sum files/*.txt >SHA256SUMS

target="$(printf 'receipt-%02d.txt' $((RANDOM % 30 + 1)))"
old="$(sed -n '2s/.* \([1-9]\) 個 .*/\1/p' "files/$target")"
sed -i "2s/ ${old} 個 / $((old % 9 + 1)) 個 /" "files/$target"
echo "$target" >"$secret/answer"

touch -r SHA256SUMS files/*.txt
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
