#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/new-ip" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
for pc in guest town; do
  netns_alive "$pc" || fail "$pc という netns が使えません。lab reset $MISSION_ID で作り直してください"
done
new="$(cat "$secret/new-ip")"

answer="$(ip netns exec guest dig +short +time=2 +tries=1 shop.lab A 2>/dev/null | tail -1 || true)"
case "$answer" in
  "$new") ok "DNS は shop.lab を、新しい店（$new）だと答えました" ;;
  "" | ";;"*) fail "guest から shop.lab の名前が引けません。town で dnsmasq が動いているかを、sudo ip netns exec town ss -ulnp で確かめましょう" ;;
  *) fail "DNS は shop.lab を、まだ $answer だと答えます。dnsmasq.conf を直してから、dnsmasq を起こし直しましょう" ;;
esac

page="$(ip netns exec guest curl -s --max-time 3 http://shop.lab/ || true)"
grep -qF "合言葉: $(cat "$secret/word")" <<<"$page" ||
  fail "guest から http://shop.lab/ を開いても、新しい店のページが出ません。/etc/hosts に shop.lab を書いていないかも確かめましょう"
ok "guest から http://shop.lab/ で、新しい店のページが開きました"
