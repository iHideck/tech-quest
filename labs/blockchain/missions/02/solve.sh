#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

address() {
  local pub
  pub=$(openssl ec -pubin -in "$1" -outform DER 2>/dev/null | tail -c 64 | xxd -p -c 64)
  echo "0x$(cast keccak "0x$pub" | cut -c 27-)"
}

cd "$WORK_DIR"
shop=$(grep -o '0x[0-9a-f]*' shop.txt)
for key in keys/*.pem; do
  if [ "$(address "$key")" = "$shop" ]; then shop_key=$key; fi
done
for order in orders/*.txt; do
  if openssl dgst -sha256 -verify "$shop_key" -signature "${order%.txt}.sig" "$order" >/dev/null; then
    basename "$order"
  fi
done >answer.txt
