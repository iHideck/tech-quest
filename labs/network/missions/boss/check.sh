#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/word" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
for pc in desk gate api; do
  netns_alive "$pc" || fail "$pc という netns が使えません。lab reset $MISSION_ID で作り直してください"
done
in_desk() { ip netns exec desk "$@" >/dev/null 2>&1; }
answer="$(ip netns exec desk dig +short +time=2 +tries=1 api.corp A 2>/dev/null | tail -1 || true)"
page="$(ip netns exec desk curl -s --max-time 3 http://api.corp:8080/status || true)"

if ! grep -qF "\"word\": \"$(cat "$secret/word")\"" <<<"$page"; then
  in_desk ping -c 1 -W 1 192.168.50.1 || fail "desk から、ゲートウェイの gate（192.168.50.1）に ping が届きません"
  in_desk ping -c 1 -W 1 10.99.0.20 || fail "desk から、API サーバー（10.99.0.20）に ping が届きません"
  in_desk nc -z -w 2 10.99.0.20 8080 || fail "desk から、API サーバーの 8080 番ポートにつながりません"
  [ "$answer" = 10.99.0.20 ] || fail "desk で api.corp を引くと「${answer:-答えなし}」が返ります。API サーバーのアドレスとちがいます"
  fail "desk から http://api.corp:8080/status の返事が取れません"
fi
[ "$answer" = 10.99.0.20 ] ||
  fail "返事は取れましたが、DNS は api.corp を「${answer:-答えなし}」と答えます。/etc/hosts ではなく、gate の DNS を直しましょう"
ok "desk から gate に届きます"
ok "desk から API サーバーに届き、8080 番につながります"
ok "DNS は api.corp を 10.99.0.20 と答えます"
ok "desk で curl http://api.corp:8080/status の返事が取れました: $page"
