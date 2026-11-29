#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/subnet" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
subnet="$(cat "$secret/subnet")"

for pc in red blue; do
  [ -e "/run/netns/$pc" ] || fail "$pc という netns がありません。sudo ip netns add $pc で作りましょう"
  netns_alive "$pc" || fail "$pc は名前だけが残っていて使えません。sudo ip netns del $pc で消してから作り直しましょう"
  want="$(cat "$secret/$pc")"
  have="$(ip -n "$pc" -4 -o addr show scope global | awk '{print $4}' | paste -sd ' ' -)"
  [ -n "$have" ] || fail "$pc にアドレスがありません。sudo ip -n $pc addr add <アドレス>/<長さ> dev eth0 で付けましょう"
  case " $have " in
    *" $want "*) ok "$pc のアドレス ${want} は、指令のとおりです" ;;
    *) fail "$pc のアドレス（$have）が指令とちがいます。ipcalc $subnet で、使えるアドレスの範囲と長さを確かめましょう" ;;
  esac
done

blue="$(cut -d/ -f1 "$secret/blue")"
ip netns exec red ping -c 1 -W 2 "$blue" >/dev/null 2>&1 ||
  fail "red から blue（$blue）へ ping が届きません。veth でつないだか、両方の線を link set … up で上げたかを確かめましょう"
ok "red から blue へ ping が届きました"
