# 04 TCP と UDP

IP は、パケットを相手のコンピューターまで運びます。そこから先、どのプログラムに渡すか、確実に届けるかを受け持つのが、トランスポート層の TCP と UDP です。この回で、次のことができるようになります。

- ポート番号と、待ち受けているプログラムを `ss` で調べる
- TCP の 3 ウェイハンドシェイクと、シーケンス番号・ACK を `tcpdump` で読む
- わざとパケットを捨てて、TCP の再送と UDP の取りこぼしを比べる

## しくみ

### ポート番号

1 台のコンピューターの中では、たくさんのプログラムが同時に通信しています。どのプログラムあてかを区別する番号が **ポート番号**（0〜65535）です。サーバーは決まった番号で **待ち受け**（listen）、クライアントは空いている番号を自動で使います。

| ポート | よく使うもの |
|---|---|
| 22 | SSH（リモートのログイン） |
| 53 | DNS（名前解決） |
| 80 | HTTP（Web） |
| 443 | HTTPS（暗号化した Web） |
| 1883 | MQTT（IoT のメッセージ） |

### TCP と UDP

**TCP** は、確実に届けることを大切にします。**UDP** は、軽く速く送ることを大切にします。

| | TCP | UDP |
|---|---|---|
| 始め方 | 先に握手をしてから送る | いきなり送る |
| 届いたかの確認 | ACK で確かめ、無ければ送り直す | しない |
| 順番 | 送った順にそろえて渡す | 届いた順に渡す |
| 向いているもの | Web・メール・ファイル | DNS・音声や動画の配信・ゲーム |

![図: 3 つのデータを送る途中で 2 つ目が失われたとき。TCP は ACK が来ないのに気づいて 2 つ目を送り直し、受け手は 1・2・3 をそろえて受け取る。UDP は送り直さないので、受け手は 1 と 3 だけを受け取る](images/tcp-udp.svg)

### 3 ウェイハンドシェイク

TCP は、データを送る前に 3 回のやりとりで通話を始めます。これを **3 ウェイハンドシェイク** と呼びます。終わるときも、おたがいに **FIN**（もう送らない）を伝えて閉じます。

```mermaid
sequenceDiagram
    participant C as クライアント
    participant S as サーバー
    Note over C,S: つなぐ（3 ウェイハンドシェイク）
    C->>S: SYN（seq=100）
    S->>C: SYN + ACK（seq=300, ack=101）
    C->>S: ACK（ack=301）
    Note over C,S: データを送る
    C->>S: データ 16 バイト（seq=101）
    S->>C: ACK（ack=117）
    Note over C,S: 閉じる
    C->>S: FIN
    S->>C: ACK
    S->>C: FIN
    C->>S: ACK
```

TCP は、送るバイトに通し番号を付けます。これが **シーケンス番号**（seq）です。受け取った側は「次はこの番号から欲しい」と **ACK**（確認応答）で返します。上の図では、101 番から 16 バイト受け取ったので、次に欲しいのは 117 番です。ACK が返ってこないと、送った側は同じデータを **再送** します。

## やってみよう

### 待ち受けているプログラムを見る

**ss** は、通信の口（**ソケット**）の一覧を出す道具です。`-t` は TCP、`-l` は待ち受けているもの、`-n` は番号のまま、`-p` はプログラムの名前も出す指定です。

`nc` で 8000 番ポートの待ち受けを裏で始めてから、見てみます。**nc**（netcat）は、TCP や UDP でデータを送ったり受けたりする道具です。`-l` で待ち受けます。

```bash
timeout 3 nc -l 8000 &
sleep 1
ss -tlnp
wait
```

```text
State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess
LISTEN 0      4096      127.0.0.11:33913      0.0.0.0:*
LISTEN 0      1            0.0.0.0:8000       0.0.0.0:*    users:(("nc",pid=14,fd=3))
```

`timeout 3` は、3 秒たったら止める指定です。`0.0.0.0:8000` は「どのアドレスあてでも、8000 番で待つ」という意味です。`127.0.0.11` の行は、Docker が用意している DNS の口です。

### 2 台を用意する

02 と同じやり方で、client と server の 2 台を作ってつなぎます。

```bash
sudo ip netns add client
sudo ip netns add server
sudo ip -n client link add eth0 type veth peer name eth0 netns server
sudo ip -n client addr add 10.4.0.10/24 dev eth0
sudo ip -n server addr add 10.4.0.20/24 dev eth0
sudo ip -n client link set eth0 up
sudo ip -n server link set eth0 up
sudo ip netns exec client ping -c 1 10.4.0.20
```

### TCP で送る

server で tcpdump と nc の待ち受けを裏で動かし、client から nc で「こんにちは」を送ります。`-N` は、送り終えたら FIN を送って閉じる指定です。

```bash
sudo ip netns exec server timeout 3 tcpdump -i eth0 -n 'tcp port 7000' &
sudo ip netns exec server nc -l 7000 > ~/hello.txt &
sleep 1
echo "こんにちは" | sudo ip netns exec client nc -N 10.4.0.20 7000
wait
cat ~/hello.txt
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
11:49:35.839350 IP 10.4.0.10.38930 > 10.4.0.20.7000: Flags [S], seq 1972721083, win 64240, options [mss 1460,sackOK,TS val 88561746 ecr 0,nop,wscale 7], length 0
11:49:35.839358 IP 10.4.0.20.7000 > 10.4.0.10.38930: Flags [S.], seq 1347391883, ack 1972721084, win 65160, options [mss 1460,sackOK,TS val 952754018 ecr 88561746,nop,wscale 7], length 0
11:49:35.839363 IP 10.4.0.10.38930 > 10.4.0.20.7000: Flags [.], ack 1, win 502, options [nop,nop,TS val 88561746 ecr 952754018], length 0
11:49:35.839381 IP 10.4.0.10.38930 > 10.4.0.20.7000: Flags [P.], seq 1:17, ack 1, win 502, options [nop,nop,TS val 88561746 ecr 952754018], length 16
11:49:35.839383 IP 10.4.0.20.7000 > 10.4.0.10.38930: Flags [.], ack 17, win 509, options [nop,nop,TS val 952754018 ecr 88561746], length 0
11:49:35.839385 IP 10.4.0.10.38930 > 10.4.0.20.7000: Flags [F.], seq 17, ack 1, win 502, options [nop,nop,TS val 88561746 ecr 952754018], length 0
11:49:35.839405 IP 10.4.0.20.7000 > 10.4.0.10.38930: Flags [F.], seq 1, ack 18, win 509, options [nop,nop,TS val 952754018 ecr 88561746], length 0
11:49:35.839413 IP 10.4.0.10.38930 > 10.4.0.20.7000: Flags [.], ack 2, win 502, options [nop,nop,TS val 88561746 ecr 952754018], length 0

8 packets captured
8 packets received by filter
0 packets dropped by kernel
こんにちは
```

`Flags` の中の文字が、パケットの役目を表します。

| 表示 | 意味 |
|---|---|
| `[S]` | SYN。つなぎたい |
| `[S.]` | SYN と ACK。いいよ、こちらもつなぎたい |
| `[.]` | ACK だけ |
| `[P.]` | データ（P は「すぐ渡して」の印）と ACK |
| `[F.]` | FIN と ACK。もう送らない |
| `[R]`・`[R.]` | RST。つながりを断る・打ち切る |

最初の 3 つが 3 ウェイハンドシェイクです。SYN と SYN+ACK の行のシーケンス番号は大きな数ですが、そのあとは tcpdump が、最初の番号を 0 として数えなおして見せています。`seq 1:17` は 1 番から 16 バイト（「こんにちは」と改行）を送ったという意味で、server は `ack 17`（次は 17 番から欲しい）と答えています。最後の 3 つで、両方から FIN を送って閉じました。図では FIN と ACK を別々に描きましたが、このように 1 つにまとめて送ることがよくあります。

### だれも待っていないポートにつなぐと

server の 7001 番では、だれも待ち受けていません。そこへつなぐと、どうなるでしょう。`-z` は、データを送らずにつながるかだけを試す指定です。

```bash
sudo ip netns exec server timeout 3 tcpdump -i eth0 -n -c 2 'tcp port 7001' &
sleep 1
```

<!-- doctest: fails -->
```bash
sudo ip netns exec client nc -z -v 10.4.0.20 7001
```

```text
nc: connect to 10.4.0.20 port 7001 (tcp) failed: Connection refused
```

```bash
wait
```

```text
11:49:38.865922 IP 10.4.0.10.55610 > 10.4.0.20.7001: Flags [S], seq 3928636334, win 64240, options [mss 1460,sackOK,TS val 88564773 ecr 0,nop,wscale 7], length 0
11:49:38.865931 IP 10.4.0.20.7001 > 10.4.0.10.55610: Flags [R.], seq 0, ack 3928636335, win 0, length 0
2 packets captured
2 packets received by filter
0 packets dropped by kernel
```

SYN に対して、server の Linux が `[R.]`（RST）で断りました。これが `Connection refused` の正体です。

### UDP で送る

`-u` を付けると、nc は UDP を使います。

```bash
sudo ip netns exec server timeout 3 nc -u -l 9000 > ~/udp.txt &
sudo ip netns exec server timeout 3 tcpdump -i eth0 -n -c 1 udp &
sleep 1
echo "やあ" | sudo ip netns exec client nc -u -w 1 10.4.0.20 9000
wait
cat ~/udp.txt
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
11:49:39.953267 IP 10.4.0.10.59122 > 10.4.0.20.9000: UDP, length 7
1 packet captured
1 packet received by filter
0 packets dropped by kernel
やあ
```

握手も ACK もなく、パケットは 1 つだけでした。送った側は、届いたかどうかを知りません。`-w 1` は、送ったあと 1 秒で終わる指定です。UDP の待ち受けは、相手が送り終えても終わりを知らされないので、`timeout 3` で止めました。

### 遅れと損失を入れる

**tc**（traffic control）の **netem** を使うと、線にわざと遅れや損失を入れられます。遠いサーバーや、電波の悪い Wi-Fi のまねができます。

> [!NOTE]
> netem は、Linux のカーネルの機能を使います。この機能が入っていない環境では、`tc qdisc add` がエラーになり、この節の続きは試せません。

まず、client から出るパケットを 100 ミリ秒遅らせます。

```bash
sudo ip netns exec client tc qdisc add dev eth0 root netem delay 100ms
sudo ip netns exec client ping -c 3 10.4.0.20
```

```text
PING 10.4.0.20 (10.4.0.20) 56(84) bytes of data.
64 bytes from 10.4.0.20: icmp_seq=1 ttl=64 time=101 ms
64 bytes from 10.4.0.20: icmp_seq=2 ttl=64 time=102 ms
64 bytes from 10.4.0.20: icmp_seq=3 ttl=64 time=103 ms

--- 10.4.0.20 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2008ms
rtt min/avg/max/mdev = 100.657/101.825/102.554/0.834 ms
```

往復の時間が、0.1 ミリ秒ほどから 100 ミリ秒ほどに増えました。次は、遅れのかわりに、client から出るパケットの 20% を捨てるようにします。

```bash
sudo ip netns exec client tc qdisc change dev eth0 root netem loss 20%
sudo ip netns exec client tc qdisc show dev eth0
```

```text
qdisc netem 8008: root refcnt 9 limit 1000 loss 20%
```

### TCP は送り直してそろえる

1 から 20000 までの数を 1 行に 1 つずつ、TCP で送ります。`seq 1 20000` は、その数をならべて出すコマンドです。

```bash
sudo ip netns exec server nc -l 7002 > ~/tcp.txt &
sleep 1
seq 1 20000 | sudo ip netns exec client nc -N 10.4.0.20 7002
wait
wc -l < ~/tcp.txt
```

```text
20000
```

20000 行すべてが届きました。本当にパケットは捨てられていたのでしょうか。netem が捨てた数と、TCP が送り直した数を見ます。**nstat** は、カーネルが数えている通信の回数を出す道具です。

```bash
sudo ip netns exec client tc -s qdisc show dev eth0
sudo ip netns exec client nstat -az TcpRetransSegs
```

```text
qdisc netem 8008: root refcnt 9 limit 1000 loss 20%
 Sent 114674 bytes 86 pkt (dropped 5, overlimits 0 requeues 0)
 backlog 0b 0p requeues 0
#kernel
TcpRetransSegs                  27                 0.0
```

この例では、netem が 5 個のパケットを捨て（`dropped 5`）、TCP は 27 回送り直して（`TcpRetransSegs`）、全部をそろえて届けました。送る側は、どれが失われたかを正確には知りません。届いたという ACK が来ないぶんをまとめて送り直すので、捨てられた数より多く送り直すこともあります。

### UDP は取りこぼす

今度は UDP で、1 から 100 までの数を 1 行ずつ、少し間をあけて送ります。UDP では、1 回の送信が 1 つのパケットになります。`for i in $(seq 1 100); do …; done` は、`i` を 1 から 100 まで変えながらくり返す書き方です。待ち受ける側の `-k` は、続けて待ち受ける指定です。

```bash
sudo ip netns exec server timeout 6 nc -u -l -k 9001 > ~/udp100.txt &
sleep 1
for i in $(seq 1 100); do echo "$i"; sleep 0.01; done | sudo ip netns exec client nc -u -w 1 10.4.0.20 9001
wait
wc -l < ~/udp100.txt
```

```text
75
```

100 個送ったのに、届いたのは 100 個より少なくなりました（この例では 75 個）。どの数が抜けたかを出してみます。`grep -vxF -f ファイル` は「ファイルに無い行だけを残す」、`paste -sd ' '` は「行を空白でつないで 1 行にする」という意味です。

```bash
seq 1 100 | grep -vxF -f ~/udp100.txt | paste -sd ' ' -
```

```text
6 15 17 20 23 24 25 38 42 49 58 62 63 66 69 73 78 80 82 85 86 90 92 97 99
```

UDP は送り直さないので、捨てられたものはそのまま失われます。音声や動画の配信では、遅れて届く古いデータより、取りこぼしても新しいデータのほうが役に立つので、UDP が使われます。

netem を外しておきます。

```bash
sudo ip netns exec client tc qdisc del dev eth0 root
```

### 片付け

```bash
sudo ip netns del client
sudo ip netns del server
```

## ミッション：ノックに応えよ

visitor が、house のどこかのポートを 1 秒ごとにノック（SYN）し続けています。何番のポートかを突き止め、house でそのポートを開けて待ち受け、visitor が渡してくる言葉を受け取りましょう。ポートと言葉は、`lab start` のたびに変わります。

```bash
lab start network-04
cat ~/missions/network-04/order.txt
```

```text
🚩 ミッション network-04「ノックに応えよ」
   目標: visitor が house のどこかのポートをノックし続けている。そのポートを突き止めて house で待ち受け、届いた言葉を ~/missions/network-04/received.txt に保存する
   作業場所: ~/missions/network-04
   教材: https://ihideck.github.io/tech-quest/network/04-tcp-udp/

準備ができました。できたら lab check network-04、困ったら lab hint network-04
🚪 指令
house（10.44.247.80）のドアを、visitor（10.44.247.200）がノックし続けている。
何番のポート（ドア）がノックされているかを突き止め、house でそのポートを開けて待ち受けよ。
visitor が渡してくる言葉を、このフォルダの received.txt に保存すればクリア。
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check network-04
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint network-04` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

house の中で tcpdump を動かすと、ノック（SYN）と、閉じたポートが断る返事（RST）が見えます。

</details>

<details markdown="1">
<summary>答えの例</summary>

house の線で、ノックのようすを捕まえます。

```bash
cd ~/missions/network-04
sudo ip netns exec house tcpdump -i eth0 -n -c 4 tcp
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
11:49:52.205122 IP 10.44.247.200.50286 > 10.44.247.80.9155: Flags [S], seq 1738526919, win 64240, options [mss 1460,sackOK,TS val 448232102 ecr 0,nop,wscale 7], length 0
11:49:52.205129 IP 10.44.247.80.9155 > 10.44.247.200.50286: Flags [R.], seq 0, ack 1738526920, win 0, length 0
11:49:53.211286 IP 10.44.247.200.50296 > 10.44.247.80.9155: Flags [S], seq 3827840070, win 64240, options [mss 1460,sackOK,TS val 448233108 ecr 0,nop,wscale 7], length 0
11:49:53.211297 IP 10.44.247.80.9155 > 10.44.247.200.50296: Flags [R.], seq 0, ack 3827840071, win 0, length 0
4 packets captured
4 packets received by filter
0 packets dropped by kernel
```

ノックされているのは 9155 番です。画面の番号を読んで、そのまま打ってもかまいません。ここでは `tshark` で、SYN だけが立ったパケットの宛先のポート（`tcp.dstport`）を取り出して、変数に入れます。`2>/dev/null` は、tshark の注意書きを隠す指定です。

```bash
port=$(sudo ip netns exec house tshark -i eth0 -c 1 -f 'tcp[tcpflags] == tcp-syn' -T fields -e tcp.dstport 2>/dev/null)
echo "$port"
```

そのポートで待ち受けます。次のノックが来ると、言葉が届いて nc が終わります。`tee` は、受け取ったものを画面に出しながら、ファイルにも書く道具です。

```bash
sudo ip netns exec house nc -l "$port" | tee received.txt
lab check network-04
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| ポート番号・待ち受け | プログラムを区別する番号・その番号で相手を待つこと |
| TCP・UDP | 確かめながら確実に届ける・確かめずに軽く送る |
| 3 ウェイハンドシェイク | SYN → SYN+ACK → ACK で TCP の通話を始める |
| シーケンス番号・ACK・再送 | バイトの通し番号・次に欲しい番号の返事・届かなかったものを送り直すこと |
| `ss -tlnp` | 待ち受けている TCP の口とプログラムを見る |
| `nc -l ポート`・`nc 相手 ポート` | 待ち受ける・つなぐ。`-u` で UDP |
| `tcpdump` の `Flags` | `[S]` SYN・`[.]` ACK・`[P.]` データ・`[F.]` FIN・`[R.]` RST |
| `tc qdisc add dev 線 root netem delay 100ms` | 線に遅れを入れる。`loss 20%` で損失 |

[つぎのレッスンへ →](05-dns-http.md)
