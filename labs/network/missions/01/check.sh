#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/path"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
path="$(cat "$secret")"
pcap="$WORK_DIR/capture.pcap"
[ -s "$pcap" ] || fail "capture.pcap がありません。tcpdump の -w capture.pcap で保存しましょう"
web="$(getent hosts web | awk '{print $1}' || true)"

fields() {
  tshark -r "$pcap" -Y "$1" -T fields -e tcp.stream 2>/dev/null | head -1 || true
}
stream="$(fields "http.request.method == \"GET\" && http.request.uri == \"$path\" && ip.dst == $web")"
[ -n "$stream" ] || fail "capture.pcap の中に、web の $path への GET が見つかりません。order.txt のパスへ curl で要求を送り、それを捕まえましょう"
ok "web の $path への要求を捕まえました"
[ -n "$(fields "tcp.stream == $stream && http.response.code == 404")" ] ||
  fail "web からの返事が入っていません。捕まえ始めてから要求を送り、返事が来たあとで止めましょう"
ok "web からの返事（404 Not Found）も捕まえました"
