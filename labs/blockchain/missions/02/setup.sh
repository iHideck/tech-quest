#!/usr/bin/env bash
# お店の鍵と、にせものの鍵を 2 つ作り、署名付きの注文書を 8 通置く。
# 本物と同じ数のにせものを、1 つのにせものの鍵で作る（「OK がいちばん多い鍵がお店の鍵」では当たらないように）
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"

cd "$WORK_DIR"
mkdir keys orders
mapfile -t letters < <(printf '%s\n' a b c | shuf)
owners=(shop fake1 fake2)
for i in 0 1 2; do
  openssl ecparam -name secp256k1 -genkey -noout -out "$secret/${owners[i]}.key"
  openssl ec -in "$secret/${owners[i]}.key" -pubout -out "keys/key-${letters[i]}.pem" 2>/dev/null
done
pub="$(openssl ec -in "$secret/shop.key" -pubout -outform DER 2>/dev/null | tail -c 64 | xxd -p -c 64)"
echo "お店のアドレス: 0x$(cast keccak "0x$pub" | cut -c 27-)" >shop.txt

genuine=$((RANDOM % 2 + 2))
forger="fake$((RANDOM % 2 + 1))"
kinds=()
for _ in $(seq "$genuine"); do kinds+=(genuine forged); done
for _ in $(seq $((8 - 2 * genuine))); do kinds+=(tampered); done
mapfile -t kinds < <(printf '%s\n' "${kinds[@]}" | shuf)

items=(えんぴつ ノート 消しゴム ボールペン 定規 のり)
for n in $(seq 1 8); do
  count=$(((RANDOM % 9 + 1) * 10))
  order="orders/order-${n}.txt"
  printf '注文書 %s\n品物: %s\n数: %s\n届け先: 本店\n' "$n" "${items[RANDOM % ${#items[@]}]}" "$count" >"$order"
  case "${kinds[n - 1]}" in
    genuine | tampered) signer=shop ;;
    forged) signer="$forger" ;;
  esac
  openssl dgst -sha256 -sign "$secret/$signer.key" -out "orders/order-${n}.sig" "$order"
  case "${kinds[n - 1]}" in
    genuine) echo "order-${n}" >>"$secret/answer" ;;
    tampered) sed -i "s/^数: ${count}\$/数: $((count * 10))/" "$order" ;;
  esac
done
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
