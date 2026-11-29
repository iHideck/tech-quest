# 03 ルーティング

ちがうサブネットへパケットを運ぶのは、ルーターの仕事です。パケットがどの道を通るかを決めることを **ルーティング** と呼びます。この回で、次のことができるようになります。

- 経路表を読み、パケットがだれに渡されるかを言える
- netns でルーターを作り、2 つのネットワークをつなぐ
- `traceroute` で道すじを調べ、TTL・ファイアウォール・NAT のしくみを知る

## しくみ

### 経路表とデフォルトゲートウェイ

どのコンピューターも **経路表** を持っています。行ごとに「この宛先なら、この線から、この相手に渡す」と書いてあります。宛先に合う行がいくつかあるときは、一番長く合う行（`/` の数字が大きい行）が選ばれます。どの行にも合わない宛先は、`default` の行に従います。`default` の渡し先を **デフォルトゲートウェイ** と呼びます。

### ルーターは別の線へ転送する

**ルーター**（router）は、2 本以上の線を持ち、受け取ったパケットを別の線へ **転送** するコンピューターです。Linux は、`net.ipv4.ip_forward` という設定を 1 にすると、ルーターとして転送します。

![図: tokyo（10.3.1.10/24）と osaka（10.3.2.10/24）の間に router がある。router は eth0 に 10.3.1.1、eth1 に 10.3.2.1 を持つ。tokyo の経路表は default via 10.3.1.1、osaka は default via 10.3.2.1。パケットが router を通ると、IP の宛先は 10.3.2.10 のまま、TTL は 64 から 63 に減り、フレームの MAC アドレスは付けかえられる](images/routing.svg)

ルーターを通っても、IP ヘッダーの宛先は変わりません。変わるのはフレームの MAC アドレスです。MAC アドレスは「となりの機械」を指すので、線ごとに付けかえます。

### TTL

IP ヘッダーには **TTL**（Time To Live）という数があります。ルーターを 1 つ通るたびに 1 ずつ減り、0 になったパケットは捨てられます。捨てたルーターは、送り主に「時間切れ」（ICMP の time exceeded）を返します。道に迷ったパケットが、いつまでも回り続けないためのしくみです。

**traceroute** は、このしくみを使って道すじを調べる道具です。TTL を 1・2・3… と増やしながら送り、時間切れを返してきたルーターを順にならべます。

### NAT

**NAT**（Network Address Translation）は、ルーターがパケットの送り主のアドレスを書きかえるしくみです。家のルーターは、家の中のプライベートアドレスを自分のアドレスに書きかえてから、インターネットへ送り出します。返事はルーターに届き、ルーターは覚えておいた対応表で、元の送り主に戻して渡します。

![図: tokyo（10.3.1.10）が osaka へ送るパケットの送り主を、router が自分のアドレス 10.3.2.1 に書きかえる。osaka は 10.3.2.1 に返事をし、router が対応表を見て、宛先を 10.3.1.10 に戻して tokyo に渡す](images/nat.svg)

Linux では、パケットの通し方を決める道具 **iptables** の **MASQUERADE** で、NAT をします。

## やってみよう

### 自分の経路表を読む

01 で見た、この練習用の Linux の経路表をもう一度見ます。

```bash
ip route
```

```text
default via 172.23.0.1 dev eth0
172.23.0.0/16 dev eth0 proto kernel scope link src 172.23.0.4
```

`ip route get` で、ある宛先にどの行が使われるかを聞けます。

```bash
ip route get 172.23.0.3
ip route get 10.9.9.9
```

```text
172.23.0.3 dev eth0 src 172.23.0.4 uid 1000
    cache
10.9.9.9 via 172.23.0.1 dev eth0 src 172.23.0.4 uid 1000
    cache
```

`172.23.0.3`（web）は同じサブネットなので、`eth0` から直接届けます。`10.9.9.9` はどの行にも合わないので、`default` の行に従って、デフォルトゲートウェイ `172.23.0.1` に渡します（`via`）。

### 2 つのネットワークとルーターを作る

図と同じネットワークを作ります。tokyo と osaka の 2 台の PC と、その間のルーター router です。

```bash
sudo ip netns add tokyo
sudo ip netns add router
sudo ip netns add osaka
sudo ip -n tokyo link add eth0 type veth peer name eth0 netns router
sudo ip -n osaka link add eth0 type veth peer name eth1 netns router
```

router は、tokyo 側の `eth0` と、osaka 側の `eth1` の 2 本の線を持ちます。アドレスを付けて、線を上げます。

```bash
sudo ip -n tokyo addr add 10.3.1.10/24 dev eth0
sudo ip -n router addr add 10.3.1.1/24 dev eth0
sudo ip -n router addr add 10.3.2.1/24 dev eth1
sudo ip -n osaka addr add 10.3.2.10/24 dev eth0
sudo ip -n tokyo link set eth0 up
sudo ip -n router link set eth0 up
sudo ip -n router link set eth1 up
sudo ip -n osaka link set eth0 up
```

### 行きの道を作る

tokyo から osaka へ ping を送ってみます。

<!-- doctest: fails -->
```bash
sudo ip netns exec tokyo ping -c 1 10.3.2.10
```

```text
ping: connect: Network is unreachable
```

tokyo の経路表には、`10.3.1.0/24` の行しかありません。osaka のネットワークへの道が無いので、送り出せません。tokyo のデフォルトゲートウェイを、router（`10.3.1.1`）にします。

```bash
sudo ip -n tokyo route add default via 10.3.1.1
sudo ip -n tokyo route
```

```text
default via 10.3.1.1 dev eth0
10.3.1.0/24 dev eth0 proto kernel scope link src 10.3.1.10
```

もう一度 ping を送ります。今度は、osaka の線で何が届いているかも、tcpdump でファイルに残しながら見てみます。

```bash
sudo ip netns exec osaka timeout 5 tcpdump -i eth0 -n -w ~/osaka.pcap icmp &
sleep 1
```

`-W 1` は、返事を 1 秒だけ待つ指定です。

<!-- doctest: fails -->
```bash
sudo ip netns exec tokyo ping -c 2 -W 1 10.3.2.10
```

```text
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.

--- 10.3.2.10 ping statistics ---
2 packets transmitted, 0 received, 100% packet loss, time 1008ms
```

返事が 1 つも来ません。osaka の線で捕まえたものを見ます。

```bash
wait
tcpdump -n -r ~/osaka.pcap
```

```text
2 packets captured
2 packets received by filter
0 packets dropped by kernel
reading from file /home/learner/osaka.pcap, link-type EN10MB (Ethernet), snapshot length 262144
11:54:55.703454 IP 10.3.1.10 > 10.3.2.10: ICMP echo request, id 53, seq 1, length 64
11:54:56.711863 IP 10.3.1.10 > 10.3.2.10: ICMP echo request, id 53, seq 2, length 64
```

ping は osaka まで届いています（`echo request`）。それなのに、osaka は返事（`echo reply`）を出していません。osaka の経路表に、tokyo のネットワーク `10.3.1.0/24` へ帰る道が無いからです。道は、行きと帰りの両方に要ります。

### 帰りの道を作る

osaka のデフォルトゲートウェイを、router の osaka 側（`10.3.2.1`）にします。

```bash
sudo ip -n osaka route add default via 10.3.2.1
sudo ip netns exec tokyo ping -c 3 10.3.2.10
```

```text
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.
64 bytes from 10.3.2.10: icmp_seq=1 ttl=63 time=0.019 ms
64 bytes from 10.3.2.10: icmp_seq=2 ttl=63 time=0.033 ms
64 bytes from 10.3.2.10: icmp_seq=3 ttl=63 time=0.031 ms

--- 10.3.2.10 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2026ms
rtt min/avg/max/mdev = 0.019/0.027/0.033/0.006 ms
```

届きました。`ttl=63` に注目しましょう。02 で同じサブネットの相手に ping したときは `ttl=64` でした。router を 1 つ通ったので、1 減っています。

router の経路表も見ておきます。

```bash
sudo ip -n router route
```

```text
10.3.1.0/24 dev eth0 proto kernel scope link src 10.3.1.1
10.3.2.0/24 dev eth1 proto kernel scope link src 10.3.2.1
```

router は 2 つのネットワークの両方に直接つながっているので、`default` が無くても、どちらへも届けられます。

### 転送を止めてみる

router が転送しているかどうかは、**sysctl**（カーネルの設定を見たり変えたりする道具）で見られます。

```bash
sudo ip netns exec router sysctl net.ipv4.ip_forward
```

```text
net.ipv4.ip_forward = 1
```

ふつうの Linux は 0（転送しない）で始まります。この練習用の Linux では、新しい netns が最初から 1 になっているので、router はすぐに働けました。0 にすると、どうなるでしょう。

```bash
sudo ip netns exec router sysctl -w net.ipv4.ip_forward=0
```

<!-- doctest: fails -->
```bash
sudo ip netns exec tokyo ping -c 1 -W 1 10.3.2.10
```

```text
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.

--- 10.3.2.10 ping statistics ---
1 packets transmitted, 0 received, 100% packet loss, time 0ms
```

router は受け取ったパケットを捨てるようになり、届かなくなりました。1 に戻します。

```bash
sudo ip netns exec router sysctl -w net.ipv4.ip_forward=1
sudo ip netns exec tokyo ping -c 1 10.3.2.10
```

### traceroute で道すじを見る

```bash
sudo ip netns exec tokyo traceroute -n 10.3.2.10
```

```text
traceroute to 10.3.2.10 (10.3.2.10), 30 hops max, 60 byte packets
 1  10.3.1.1  0.034 ms  0.003 ms  0.001 ms
 2  10.3.2.10  0.005 ms  0.002 ms  0.002 ms
```

1 つ目に router（`10.3.1.1`）、2 つ目に osaka が出ました。数字は、3 回ためした往復の時間です。

TTL を 1 にした ping を送ると、router で時間切れになるようすが見えます。`-t` は TTL を決める指定です。

<!-- doctest: fails -->
```bash
sudo ip netns exec tokyo ping -c 1 -t 1 10.3.2.10
```

```text
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.
From 10.3.1.1 icmp_seq=1 Time to live exceeded

--- 10.3.2.10 ping statistics ---
1 packets transmitted, 0 received, +1 errors, 100% packet loss, time 0ms
```

### ファイアウォールで止める

**ファイアウォール**（firewall）は、決まりに合うパケットを通したり捨てたりするしくみです。Linux では、NAT と同じ `iptables` で決まりを足します。router で、中継する（`FORWARD`）ICMP（ping）を捨てる（`DROP`）決まりを足してみます。`-A` は、決まりを最後に足す指定です。

```bash
sudo ip netns exec router iptables -A FORWARD -p icmp -j DROP
```

<!-- doctest: fails -->
```bash
sudo ip netns exec tokyo ping -c 1 -W 1 10.3.2.10
```

```text
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.

--- 10.3.2.10 ping statistics ---
1 packets transmitted, 0 received, 100% packet loss, time 0ms
```

捨てられたパケットには、返事も「断り」も返ってきません。決まりの一覧は `-L` で見ます。`-n` は番号のまま、`--line-numbers` は決まりに番号を付けて出す指定です。

```bash
sudo ip netns exec router iptables -L FORWARD -n --line-numbers
```

```text
Chain FORWARD (policy ACCEPT)
num  target     prot opt source               destination
1    DROP       1    --  0.0.0.0/0            0.0.0.0/0
```

`policy ACCEPT` は「どの決まりにも合わなければ通す」、`prot` の `1` は ICMP の番号です（TCP は `6`、UDP は `17`）。`-D` で、番号を指定して決まりを消します。

```bash
sudo ip netns exec router iptables -D FORWARD 1
sudo ip netns exec tokyo ping -c 1 10.3.2.10
```

### NAT で送り主を書きかえる

osaka の帰りの道を消して、もう一度届かない状態にします。

```bash
sudo ip -n osaka route del default
```

今度は osaka の経路表を直さずに、router で NAT をします。`-t nat` は NAT の表、`POSTROUTING` は「送り出す直前」、`-o eth1` は「osaka 側の線から出るとき」という意味です。

```bash
sudo ip netns exec router iptables -t nat -A POSTROUTING -o eth1 -j MASQUERADE
sudo ip netns exec osaka timeout 5 tcpdump -i eth0 -n -c 2 icmp &
sleep 1
sudo ip netns exec tokyo ping -c 1 10.3.2.10
wait
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
PING 10.3.2.10 (10.3.2.10) 56(84) bytes of data.
64 bytes from 10.3.2.10: icmp_seq=1 ttl=63 time=0.072 ms

--- 10.3.2.10 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.072/0.072/0.072/0.000 ms
11:55:04.873964 IP 10.3.2.1 > 10.3.2.10: ICMP echo request, id 97, seq 1, length 64
11:55:04.873991 IP 10.3.2.10 > 10.3.2.1: ICMP echo reply, id 97, seq 1, length 64
2 packets captured
2 packets received by filter
0 packets dropped by kernel
```

osaka に届いたパケットの送り主が、tokyo（`10.3.1.10`）ではなく router（`10.3.2.1`）になっています。osaka は、同じサブネットの router に返事をすればよいので、帰りの道が無くても返事ができました。router が覚えている対応表は、`conntrack` で見られます。

```bash
sudo ip netns exec router conntrack -L
```

```text
icmp     1 29 src=10.3.1.10 dst=10.3.2.10 type=8 code=0 id=97 src=10.3.2.10 dst=10.3.2.1 type=0 code=0 id=97 mark=0 use=1
conntrack v1.4.8 (conntrack-tools): 1 flow entries have been shown.
```

前半の `src=10.3.1.10 dst=10.3.2.10` が行き、後半の `src=10.3.2.10 dst=10.3.2.1` が帰りです。router は、帰りの宛先 `10.3.2.1` を `10.3.1.10` に戻して tokyo に渡します。

### 片付け

```bash
sudo ip netns del tokyo
sudo ip netns del router
sudo ip netns del osaka
```

## ミッション：ルーターを作れ

west と east の 2 つのネットワークが、ルーター gw の両側にあります。ところが、west から east へ ping が届きません。gw が中継するように直しましょう。アドレスは、`lab start` のたびに変わります。

```bash
lab start network-03
cat ~/missions/network-03/order.txt
```

```text
🚩 ミッション network-03「ルーターを作れ」
   目標: west と east の 2 つのネットワークの間を、ルーター gw が中継するように直し、west から east へ ping を通す
   作業場所: ~/missions/network-03
   教材: https://ihideck.github.io/tech-quest/network/03-routing/

準備ができました。できたら lab check network-03、困ったら lab hint network-03
🛰️ 指令
west（10.31.226.0/24）と east（10.35.190.0/24）は、ルーター gw の両側にある。
ところが、west から east の 10.35.190.10 へ ping が届かない。
gw が 2 つのネットワークの間を中継するように直し、west から east へ ping を通せ。
新しい線は足さないこと（west と east を直接つながない）。
```

できたと思ったら、採点します。採点では、ping が届くことと、traceroute の道すじが gw を通ることを確かめます。

<!-- doctest: fails -->
```bash
lab check network-03
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint network-03` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

まず `sudo ip -n west -4 -br addr`・`sudo ip -n gw -4 -br addr`・`sudo ip -n east -4 -br addr` で、それぞれのアドレスを調べましょう。`-br` は線ごとに 1 行で出す指定で、左から線の名前・状態・アドレスがならびます。

</details>

<details markdown="1">
<summary>答えの例</summary>

gw のアドレスを調べて、変数に入れます。`${gw_west%/*}` は、`/` から右を取りのぞいて、アドレスだけを残す書き方です。

```bash
cd ~/missions/network-03
sudo ip -n gw -4 -br addr
gw_west=$(sudo ip -n gw -4 -br addr show dev to-west | awk '{print $3}')
gw_east=$(sudo ip -n gw -4 -br addr show dev to-east | awk '{print $3}')
echo "gw の west 側: ${gw_west%/*}  east 側: ${gw_east%/*}"
```

gw の転送を始め、west と east の両方に、gw をデフォルトゲートウェイにする道を足します。

```bash
sudo ip netns exec gw sysctl -w net.ipv4.ip_forward=1
sudo ip -n west route add default via "${gw_west%/*}"
sudo ip -n east route add default via "${gw_east%/*}"
east=$(sudo ip -n east -4 -br addr show dev eth0 | awk '{print $3}')
sudo ip netns exec west ping -c 3 "${east%/*}"
sudo ip netns exec west traceroute -n "${east%/*}"
lab check network-03
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| 経路表・デフォルトゲートウェイ | 宛先ごとの渡し先の表と、どの行にも合わないときの渡し先 |
| ルーター・転送 | 受け取ったパケットを別の線へ送り出すこと。`net.ipv4.ip_forward=1` |
| TTL | ルーターを通るたびに 1 減る数。0 で捨てられる |
| ファイアウォール | 決まりに合うパケットを通したり捨てたりする |
| NAT・MASQUERADE | 送り主のアドレスを、ルーターのアドレスに書きかえる |
| `ip route`・`ip route get 宛先` | 経路表を見る・その宛先に使われる行を聞く |
| `ip route add default via ゲートウェイ` | デフォルトゲートウェイを決める |
| `sysctl -w net.ipv4.ip_forward=1` | 転送を始める |
| `traceroute -n 宛先` | 道すじを調べる |
| `iptables -A FORWARD … -j DROP`・`-L FORWARD -n --line-numbers`・`-D FORWARD 番号` | 中継するパケットを捨てる決まりを足す・一覧を見る・消す |
| `iptables -t nat -A POSTROUTING -o 線 -j MASQUERADE` | その線から出るパケットに NAT をする |

[つぎのレッスンへ →](04-tcp-udp.md)
