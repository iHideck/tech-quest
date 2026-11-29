# 02 IP アドレスとサブネット

IP アドレスは、ネットワークの上の住所です。住所には「どの町か」と「町の中のどの家か」の 2 つの部分があります。この回で、次のことができるようになります。

- IP アドレスを 2 進数で読み、ネットワークの部分とホストの部分に分ける
- `/24` のような長さから、機械に付けられるアドレスの範囲を求める
- 1 台の Linux の中に 2 台の PC を作ってつなぎ、ping と ARP を見る

## しくみ

### アドレスは 32 個の 0 と 1

IPv4 のアドレスは、0 か 1 が 32 個ならんだものです（32 **ビット**）。人が読みやすいように、8 ビットずつ 4 つに区切って 10 進数で書きます。`192.168.2.10` の 1 つ目の `192` は、2 進数で `11000000` です。

![図: 192.168.2.10/24 を 2 進数で書くと、左の 24 ビットがネットワーク部、右の 8 ビットがホスト部になる。サブネットマスク 255.255.255.0 はネットワーク部が 1、ホスト部が 0。ホスト部を全部 0 にしたものがネットワークのアドレス 192.168.2.0、全部 1 にしたものがブロードキャスト 192.168.2.255](images/subnet.svg)

アドレスは、左の **ネットワーク部**（どのネットワークか）と、右の **ホスト部**（その中のどの機械か）に分かれます。`192.168.2.10/24` の `/24` は「左から 24 ビットがネットワーク部」という意味です。この書き方を **CIDR**（サイダー）表記と呼びます。

同じことを、ネットワーク部を 1、ホスト部を 0 にした **サブネットマスク** `255.255.255.0` で書くこともあります。ネットワーク部が同じアドレスの集まりを **サブネット** と呼びます。同じサブネットの機械どうしは、ルーターを通さずに直接やりとりできます。

### 機械に付けられないアドレスが 2 つある

サブネットの中には、機械に付けられないアドレスが 2 つあります。

| アドレス | ホスト部 | 役目 |
|---|---|---|
| **ネットワークのアドレス** | 全部 0 | サブネットそのものを指す名前（`192.168.2.0/24`） |
| **ブロードキャストのアドレス** | 全部 1 | サブネットの全員あて（`192.168.2.255`） |

長さが 1 増えると、サブネットの大きさは半分になります。

| 長さ | サブネットマスク | アドレスの数 | 機械に付けられる数 |
|---|---|---|---|
| `/24` | `255.255.255.0` | 256 | 254 |
| `/25` | `255.255.255.128` | 128 | 126 |
| `/26` | `255.255.255.192` | 64 | 62 |
| `/27` | `255.255.255.224` | 32 | 30 |
| `/28` | `255.255.255.240` | 16 | 14 |
| `/29` | `255.255.255.248` | 8 | 6 |
| `/30` | `255.255.255.252` | 4 | 2 |

### プライベートアドレス

家や会社の中では、決められた範囲のアドレスを自由に使えます。これを **プライベートアドレス** と呼びます（RFC 1918 という決まりで定められています）。インターネットの上で重ならないように配られるアドレスは **グローバルアドレス** と呼びます。

| 範囲 | CIDR 表記 |
|---|---|
| `10.0.0.0` 〜 `10.255.255.255` | `10.0.0.0/8` |
| `172.16.0.0` 〜 `172.31.255.255` | `172.16.0.0/12` |
| `192.168.0.0` 〜 `192.168.255.255` | `192.168.0.0/16` |

01 で見たこの練習用の Linux のアドレス `172.23.0.4` も、プライベートアドレスです。

### ARP で MAC アドレスを聞く

同じサブネットの相手へ送るときは、フレームに相手の MAC アドレスを書きます（01 の封筒の図）。IP アドレスしか知らないときに、MAC アドレスを調べるしくみが **ARP** です。「`192.168.2.20` の人、MAC アドレスを教えて」と全員に聞き（ブロードキャスト）、本人だけが答えます。答えは **ARP テーブル** にしばらく覚えておきます。

## やってみよう

### ipcalc で計算する

**ipcalc** は、アドレスと長さから、サブネットの範囲を計算する道具です。

```bash
ipcalc 192.168.2.10/24
```

```text
Address:   192.168.2.10         11000000.10101000.00000010. 00001010
Netmask:   255.255.255.0 = 24   11111111.11111111.11111111. 00000000
Wildcard:  0.0.0.255            00000000.00000000.00000000. 11111111
=>
Network:   192.168.2.0/24       11000000.10101000.00000010. 00000000
HostMin:   192.168.2.1          11000000.10101000.00000010. 00000001
HostMax:   192.168.2.254        11000000.10101000.00000010. 11111110
Broadcast: 192.168.2.255        11000000.10101000.00000010. 11111111
Hosts/Net: 254                   Class C, Private Internet
```

右の 2 進数の、すき間の左がネットワーク部、右がホスト部です。`HostMin` と `HostMax` が、機械に付けられるアドレスの一番小さいものと一番大きいものです。`Private Internet` は、プライベートアドレスだという印です。

長さが 8 の倍数でないと、すき間が 4 つ目の数の途中に入ります。

```bash
ipcalc -b 10.42.7.77/27
```

```text
Address:   10.42.7.77
Netmask:   255.255.255.224 = 27
Wildcard:  0.0.0.31
=>
Network:   10.42.7.64/27
HostMin:   10.42.7.65
HostMax:   10.42.7.94
Broadcast: 10.42.7.95
Hosts/Net: 30                    Class A, Private Internet
```

`-b` は、2 進数を省く指定です。`/27` のサブネットは 32 個ずつに区切られるので、`10.42.7.77` は `64`〜`95` の組に入ります。

### 2 台の PC を作る

**netns**（ネットワークの名前空間）を使うと、1 台の Linux の中に、線・アドレス・経路表を別々に持つ小さな PC を何台も作れます。**veth** は、2 つの netns をつなぐ仮想の LAN ケーブルです。両端が 1 組になっていて、片方に入れたものがもう片方から出てきます。

![図: pc1 と pc2 という 2 つの netns を、1 本の veth でつなぐ。両端の名前はどちらも eth0 で、pc1 は 192.168.2.10/24、pc2 は 192.168.2.20/24](images/two-pcs.svg)

まず、2 台の PC を作ります。

```bash
sudo ip netns add pc1
sudo ip netns add pc2
ip netns list
```

```text
pc2
pc1
```

> [!TIP]
> 練習用の Linux を止めて起こし直すと、netns は使えなくなり、`ip netns list` に名前だけが残ります。同じ名前で `ip netns add` すると `File exists` で失敗するので、`sudo ip netns del pc1` で消してから作り直しましょう。

次に、ケーブルでつなぎます。`ip -n pc1` は「pc1 の中で `ip` を動かす」という意味です。pc1 の中に `eth0` を作り、もう片方の端（`peer`）を pc2 の中の `eth0` にします。

```bash
sudo ip -n pc1 link add eth0 type veth peer name eth0 netns pc2
```

アドレスを付けて、線を上げます（`up`）。線は、上げるまで使えません。

```bash
sudo ip -n pc1 addr add 192.168.2.10/24 dev eth0
sudo ip -n pc2 addr add 192.168.2.20/24 dev eth0
sudo ip -n pc1 link set eth0 up
sudo ip -n pc2 link set eth0 up
sudo ip -n pc1 -4 addr show eth0
```

```text
11: eth0@if11: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default qlen 1000 link-netns pc2
    inet 192.168.2.10/24 scope global eth0
       valid_lft forever preferred_lft forever
```

`-4` は、IPv4 のアドレスだけを出す指定です。`link-netns pc2` は、ケーブルの向こうの端が pc2 にあるという意味です。

### ping でつながりを確かめる

**ping** は、相手に「聞こえますか」と小さなパケット（echo request）を送り、返事（echo reply）を待つ道具です。どちらも **ICMP** という、つながりの具合を知らせ合うための決まりのパケットです。`ip netns exec pc1` を前に付けると、pc1 の中でコマンドを動かせます。

```bash
sudo ip netns exec pc1 ping -c 3 192.168.2.20
```

```text
PING 192.168.2.20 (192.168.2.20) 56(84) bytes of data.
64 bytes from 192.168.2.20: icmp_seq=1 ttl=64 time=0.024 ms
64 bytes from 192.168.2.20: icmp_seq=2 ttl=64 time=0.076 ms
64 bytes from 192.168.2.20: icmp_seq=3 ttl=64 time=0.047 ms

--- 192.168.2.20 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2060ms
rtt min/avg/max/mdev = 0.024/0.049/0.076/0.021 ms
```

`-c 3` は、3 回だけ送る指定です。3 回とも返事が来ました（`0% packet loss`）。`time` は、行って帰ってくるまでの時間です。

### ARP を見る

pc1 の ARP テーブルを見ます。

```bash
sudo ip -n pc1 neigh
sudo ip -n pc2 link show eth0
```

```text
192.168.2.20 dev eth0 lladdr 62:44:c1:5f:a6:e7 REACHABLE
11: eth0@if11: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP mode DEFAULT group default qlen 1000
    link/ether 62:44:c1:5f:a6:e7 brd ff:ff:ff:ff:ff:ff link-netns pc1
```

pc1 は、`192.168.2.20` の MAC アドレス（`lladdr`）を覚えていました。pc2 の `link/ether` と同じです。

ARP のやりとりそのものも捕まえてみます。pc1 の ARP テーブルを消して（`flush`）から、pc2 の線で待ちかまえ、pc1 から 1 回だけ ping を送ります。`-e` は MAC アドレスも出す指定、`-c 4` は 4 つ捕まえたら止まる指定です。

```bash
sudo ip -n pc1 neigh flush all
sudo ip netns exec pc2 timeout 5 tcpdump -i eth0 -n -e -c 4 'arp or icmp' &
sleep 1
sudo ip netns exec pc1 ping -c 1 192.168.2.20
wait
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
PING 192.168.2.20 (192.168.2.20) 56(84) bytes of data.
64 bytes from 192.168.2.20: icmp_seq=1 ttl=64 time=0.061 ms

--- 192.168.2.20 ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 0.061/0.061/0.061/0.000 ms
11:33:23.914331 ba:7d:f0:f0:08:24 > ff:ff:ff:ff:ff:ff, ethertype ARP (0x0806), length 42: Request who-has 192.168.2.20 tell 192.168.2.10, length 28
11:33:23.914348 62:44:c1:5f:a6:e7 > ba:7d:f0:f0:08:24, ethertype ARP (0x0806), length 42: Reply 192.168.2.20 is-at 62:44:c1:5f:a6:e7, length 28
11:33:23.914351 ba:7d:f0:f0:08:24 > 62:44:c1:5f:a6:e7, ethertype IPv4 (0x0800), length 98: 192.168.2.10 > 192.168.2.20: ICMP echo request, id 43, seq 1, length 64
11:33:23.914369 62:44:c1:5f:a6:e7 > ba:7d:f0:f0:08:24, ethertype IPv4 (0x0800), length 98: 192.168.2.20 > 192.168.2.10: ICMP echo reply, id 43, seq 1, length 64
4 packets captured
4 packets received by filter
0 packets dropped by kernel
```

1 つ目が、全員あて（`ff:ff:ff:ff:ff:ff`）の「`192.168.2.20` はだれ？ `192.168.2.10` に教えて」です。2 つ目で pc2 が「それは私。MAC は `62:44:…`」と答えます。MAC アドレスが分かってから、3 つ目で ping が送られています。

### サブネットがちがうと届かない

pc2 のアドレスを、別のサブネット `192.168.3.20/24` に付けかえてみます。

```bash
sudo ip -n pc2 addr del 192.168.2.20/24 dev eth0
sudo ip -n pc2 addr add 192.168.3.20/24 dev eth0
```

同じケーブルでつながっているのに、ping が送れません。

<!-- doctest: fails -->
```bash
sudo ip netns exec pc1 ping -c 1 192.168.3.20
```

```text
ping: connect: Network is unreachable
```

pc1 の経路表を見ると、理由が分かります。

```bash
sudo ip -n pc1 route
```

```text
192.168.2.0/24 dev eth0 proto kernel scope link src 192.168.2.10
```

pc1 が知っているのは「`192.168.2.0/24` は `eth0` の先にいる」ことだけです。`192.168.3.20` は自分のサブネットの外なので、どこへ送ればよいか分かりません。ちがうサブネットへは、ルーターに運んでもらいます。それが次のレッスンです。

pc2 のアドレスを元に戻しておきます。

```bash
sudo ip -n pc2 addr del 192.168.3.20/24 dev eth0
sudo ip -n pc2 addr add 192.168.2.20/24 dev eth0
sudo ip netns exec pc1 ping -c 1 192.168.2.20
```

### 片付け

netns を消すと、中の veth も両端まとめて消えます。

```bash
sudo ip netns del pc1
sudo ip netns del pc2
ip netns list
```

## ミッション：2 台の PC をつなげ

指令書に書かれたサブネットで、red と blue の 2 台をつなぎましょう。サブネットの大きさは、`lab start` のたびに変わります。

```bash
lab start network-02
cat ~/missions/network-02/order.txt
```

```text
🚩 ミッション network-02「2 台の PC をつなげ」
   目標: red と blue という 2 つの netns を veth でつなぎ、指令書のサブネットのアドレスを付けて、red から blue へ ping を通す
   作業場所: ~/missions/network-02
   教材: https://ihideck.github.io/tech-quest/network/02-ip-address/

準備ができました。できたら lab check network-02、困ったら lab hint network-02
🖧 指令
サブネット 10.21.135.240/28 の中で、red と blue という 2 台の PC（netns）をつなげ。
- red には、このサブネットで使えるアドレスのうち、一番小さいものを付ける
- blue には、このサブネットで使えるアドレスのうち、一番大きいものを付ける
- アドレスには /28 を付けること
red から blue へ ping が届けばクリア。
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check network-02
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint network-02` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`ipcalc` にサブネットを渡すと、使えるアドレスの一番小さいもの（`HostMin`）と一番大きいもの（`HostMax`）が分かります。

</details>

<details markdown="1">
<summary>答えの例</summary>

指令書からサブネットを取り出して、`ipcalc` で `HostMin` と `HostMax` を調べ、変数に入れます。`-n` は、色を付けずに出す指定です。`${subnet#*/}` は、`/` より左を取りのぞいて、長さだけを残す書き方です。

```bash
cd ~/missions/network-02
subnet=$(grep -oE '10\.[0-9.]+/[0-9]+' order.txt)
ipcalc -nb "$subnet"
first=$(ipcalc -nb "$subnet" | awk '/HostMin/ {print $2}')
last=$(ipcalc -nb "$subnet" | awk '/HostMax/ {print $2}')
prefix=${subnet#*/}
echo "red: $first/$prefix  blue: $last/$prefix"
```

あとは「やってみよう」と同じ手順でつなぎます。

```bash
sudo ip netns add red
sudo ip netns add blue
sudo ip -n red link add eth0 type veth peer name eth0 netns blue
sudo ip -n red addr add "$first/$prefix" dev eth0
sudo ip -n blue addr add "$last/$prefix" dev eth0
sudo ip -n red link set eth0 up
sudo ip -n blue link set eth0 up
sudo ip netns exec red ping -c 3 "$last"
lab check network-02
```

```text
🔍 network-02「2 台の PC をつなげ」を確かめています…
✅ red のアドレス 10.21.135.241/28 は、指令のとおりです
✅ blue のアドレス 10.21.135.254/28 は、指令のとおりです
✅ red から blue へ ping が届きました
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| ネットワーク部・ホスト部 | アドレスの「どのネットワークか」と「その中のどの機械か」 |
| CIDR 表記・サブネットマスク | `/24` と `255.255.255.0`。どちらもネットワーク部の長さを表す |
| ネットワーク・ブロードキャストのアドレス | ホスト部が全部 0・全部 1。機械には付けない |
| プライベートアドレス | `10.0.0.0/8`・`172.16.0.0/12`・`192.168.0.0/16` |
| ARP | IP アドレスから MAC アドレスを聞くしくみ。`ip neigh` で見る |
| `ipcalc アドレス/長さ` | サブネットの範囲を計算する |
| `ip netns add`・`ip -n 名前`・`ip netns exec 名前` | 小さな PC を作る・その中で `ip` を動かす・その中でコマンドを動かす |
| `ip link add … type veth peer name …` | 2 つの netns をケーブルでつなぐ |
| `ping -c 回数 相手` | 相手に届くかを確かめる |

[つぎのレッスンへ →](03-routing.md)
