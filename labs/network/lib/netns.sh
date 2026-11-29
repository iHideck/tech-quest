# shellcheck shell=bash
# ネットワークのミッションが、練習用の小さなネットワーク（netns と veth）を作り直すのに使う。root で動かす

# netns を、中で動いているプロセスごと消す。無ければ何もしない
netns_remove() {
  local name pids
  for name in "$@"; do
    if [ -e "/run/netns/$name" ]; then
      mapfile -t pids < <(ip netns pids "$name" 2>/dev/null)
      if [ ${#pids[@]} -gt 0 ]; then
        kill "${pids[@]}" 2>/dev/null || true
        sleep 0.3
        kill -9 "${pids[@]}" 2>/dev/null || true
      fi
      ip netns delete "$name"
    fi
    rm -rf "/etc/netns/$name"
  done
}

# netns が使えるか。練習用の Linux を起こし直すと、/run/netns に名前だけが残って使えなくなる
netns_alive() {
  ip netns exec "$1" true 2>/dev/null
}

# netns を、まっさらに作り直す。lo（自分あての線）も上げる。
# このコースは IPv4 だけを扱うので、tcpdump に IPv6 の案内が混ざらないよう IPv6 を止める
netns_fresh() {
  local name
  for name in "$@"; do
    netns_remove "$name"
    ip netns add "$name"
    ip netns exec "$name" sysctl -qw net.ipv6.conf.all.disable_ipv6=1 net.ipv6.conf.default.disable_ipv6=1
    ip -n "$name" link set lo up
  done
}

# 2 つの netns を veth の線でつなぐ。使い方: veth_link <netns1> <線の名前1> <netns2> <線の名前2>
veth_link() {
  ip -n "$1" link add "$2" type veth peer name "$4" netns "$3"
  ip -n "$1" link set "$2" up
  ip -n "$3" link set "$4" up
}

# netns の中で、動き続けるプログラムを裏で起こす。
# 出力を閉じておかないと、lab が準備の終わりを待ち続けてしまう
netns_daemon() {
  local name="$1"
  shift
  setsid ip netns exec "$name" "$@" >/dev/null 2>&1 </dev/null &
}

# netns の中で、アドレスとポートの待ち受けが始まるまで待つ（5 秒まで）。使い方: wait_tcp <netns> <アドレス>:<ポート>
wait_tcp() {
  local name="$1" listen="$2"
  for _ in $(seq 50); do
    if ip netns exec "$name" ss -Htln "src $listen" | grep -q .; then
      return 0
    fi
    sleep 0.1
  done
  return 1
}
