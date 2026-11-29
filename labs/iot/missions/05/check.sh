#!/usr/bin/env bash
# 1885 番のブローカーに、名無し・sensor・viewer でつなぎ、読み書きが許したとおりかを確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/sensor" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
sensor=(-u sensor -P "$(cat "$secret/sensor")")
viewer=(-u viewer -P "$(cat "$secret/viewer")")
broker=(-h localhost -p 1885)

if ! ss -ltn 'sport = :1885' | grep -q LISTEN; then
  fail "1885 番でブローカーが動いていません。~/missions/iot-05 で mosquitto -c mosquitto.conf -d を打って起こしてください"
fi
if mosquitto_pub "${broker[@]}" -t sensors/check -m anonymous >/dev/null 2>&1; then
  fail "名無しでもつなげてしまいます。mosquitto.conf に allow_anonymous false を書いてください"
fi
ok "名無しは断られました"
mosquitto_sub "${broker[@]}" "${sensor[@]}" -t 'sensors/#' -E >/dev/null 2>&1 ||
  fail "sensor でつなげません。accounts.txt のパスワードで password_file を作り、mosquitto.conf に書いてください"
mosquitto_sub "${broker[@]}" "${viewer[@]}" -t 'sensors/#' -E >/dev/null 2>&1 ||
  fail "viewer でつなげません。accounts.txt のパスワードで password_file に足してください"
ok "sensor と viewer は、パスワードでつなげました"

# sensor と viewer の両方で購読しておき、両方から送る。だれのメッセージが、だれに届くかで ACL を確かめる
seen_by_viewer="$(mktemp)"
seen_by_sensor="$(mktemp)"
trap 'rm -f "$seen_by_viewer" "$seen_by_sensor"' EXIT
mosquitto_sub "${broker[@]}" "${viewer[@]}" -t 'sensors/#' -F '%p' -W 4 >"$seen_by_viewer" 2>/dev/null &
mosquitto_sub "${broker[@]}" "${sensor[@]}" -t 'sensors/#' -F '%p' -W 4 >"$seen_by_sensor" 2>/dev/null &
sleep 1
from_sensor="from-sensor-$(openssl rand -hex 3)"
from_viewer="from-viewer-$(openssl rand -hex 3)"
mosquitto_pub "${broker[@]}" "${sensor[@]}" -t sensors/check -q 1 -m "$from_sensor"
mosquitto_pub "${broker[@]}" "${viewer[@]}" -t sensors/check -q 1 -m "$from_viewer"
wait

if ! grep -qx "$from_sensor" "$seen_by_viewer"; then
  fail "sensor が sensors/ に送ったメッセージが、viewer に届きません。ACL で sensor に write、viewer に read を許してください"
fi
if grep -qx "$from_sensor" "$seen_by_sensor"; then
  fail "sensor が sensors/# を読めてしまいます。sensor は送るだけ（topic write）にしてください"
fi
if grep -qx "$from_viewer" "$seen_by_viewer"; then
  fail "viewer が sensors/ に送れてしまいます。viewer は読むだけ（topic read）にしてください"
fi
ok "sensor は送るだけ、viewer は読むだけになっています"
