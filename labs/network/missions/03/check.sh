#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/east" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
for pc in west gw east; do
  netns_alive "$pc" || fail "$pc という netns が使えません。lab reset $MISSION_ID で作り直してください"
done
east="$(cat "$secret/east")"
gw_west="$(cat "$secret/gw-west")"

if ! ip netns exec west ping -c 2 -W 2 "$east" >/dev/null 2>&1; then
  ip -n west route get "$east" >/dev/null 2>&1 ||
    fail "west の経路表に、east（$east）へ行く道がありません。sudo ip -n west route で確かめ、gw をデフォルトゲートウェイにしましょう"
  [ "$(ip netns exec gw sysctl -n net.ipv4.ip_forward)" = 1 ] ||
    fail "gw が、受け取ったパケットを転送していません。gw の net.ipv4.ip_forward を確かめましょう"
  fail "west から east（$east）へ ping が届きません。east から west へ帰る道もあるかを、sudo ip -n east route で確かめましょう"
fi
ok "west から east へ ping が届きました"

hops="$(ip netns exec west traceroute -n -q 1 -w 1 -m 4 "$east" 2>/dev/null | awk 'NR > 1 {print $2}' | paste -sd ' ' - || true)"
[ "$hops" = "$gw_west $east" ] ||
  fail "west から east への道すじが「$hops」です。gw（$gw_west）を 1 つだけ通る道にしましょう"
ok "道すじは west → gw（$gw_west）→ east です"
