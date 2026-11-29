# 01 層とパケット

Web のページを開くと、裏では小さなデータの粒が何往復もしています。この回で、次のことができるようになります。

- TCP/IP の 4 つの層と、それぞれの役目を言える
- 自分の MAC アドレス・IP アドレス・経路を、`ip` コマンドで調べる
- `tcpdump` と `tshark` で本物のパケットを捕まえ、中の層を読む

## しくみ

### 仕事を 4 つの層で分ける

ネットワークの仕事は、**層**（layer）に分けて分担します。上の層は、下の層がどう運ぶかを気にしなくてよくなります。インターネットで使う分け方は **TCP/IP** の 4 つの層です。説明では、7 つに分けた **OSI 参照モデル** もよく使われます。

![図: TCP/IP の 4 つの層（アプリケーション・トランスポート・インターネット・ネットワークインターフェース）と、OSI 参照モデルの 7 つの層の対応。それぞれの層の例（HTTP・TCP・IP・イーサネット）と、宛先の書き方（ポート番号・IP アドレス・MAC アドレス）を並べている](images/layers.svg)

| 層 | 役目 | 例 |
|---|---|---|
| アプリケーション層 | アプリどうしの決まりごと | HTTP・DNS |
| トランスポート層 | どのプログラムに渡すか。確実に届けるか | TCP・UDP |
| インターネット層 | どのコンピューターに届けるか | IP |
| ネットワークインターフェース層 | となりの機械まで運ぶ | イーサネット・Wi-Fi |

### 封筒を重ねて送る（カプセル化）

送るデータは、層を下りるたびに、その層の **ヘッダー**（宛先などを書いた荷札）を付けられます。封筒を何重にも重ねるようなものです。これを **カプセル化** と呼びます。受け取った側は、層を上りながら 1 枚ずつ封筒を開けます。

![図: アプリのデータに TCP ヘッダーが付いてセグメントに、IP ヘッダーが付いてパケットに、イーサネットのヘッダーが付いてフレームになる。受け取る側は逆の順に外す](images/encapsulation.svg)

同じデータでも、どの層まで包んだかで呼び名が変わります。

| 付いたヘッダー | 呼び名 |
|---|---|
| TCP ヘッダー | **セグメント** |
| IP ヘッダー | **パケット** |
| イーサネットのヘッダー | **フレーム** |

ふだんは、まとめて「パケット」と呼ぶこともよくあります。

### 3 つの宛先

ヘッダーには、層ごとにちがう宛先が書いてあります。

| 宛先 | 層 | 何を指すか | 例 |
|---|---|---|---|
| **MAC アドレス** | ネットワークインターフェース層 | 同じ線につながる、となりの機械 | `5e:11:0e:40:69:3f` |
| **IP アドレス** | インターネット層 | 最後に届けたいコンピューター | `172.23.0.3` |
| **ポート番号** | トランスポート層 | そのコンピューターの中の、どのプログラムか | `80`（Web） |

## やってみよう

練習用の Linux に入って、上から順に打ってみましょう。

### 自分の宛先を調べる

ネットワークの設定は `ip` コマンドで見ます。まず、線（**インターフェース**）の一覧です。

```bash
ip -br link
```

```text
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
tunl0@NONE       DOWN           0.0.0.0 <NOARP>
gre0@NONE        DOWN           0.0.0.0 <NOARP>
gretap0@NONE     DOWN           00:00:00:00:00:00 <BROADCAST,MULTICAST>
erspan0@NONE     DOWN           00:00:00:00:00:00 <BROADCAST,MULTICAST>
ip_vti0@NONE     DOWN           0.0.0.0 <NOARP>
ip6_vti0@NONE    DOWN           :: <NOARP>
sit0@NONE        DOWN           0.0.0.0 <NOARP>
ip6tnl0@NONE     DOWN           :: <NOARP>
ip6gre0@NONE     DOWN           :: <NOARP>
eth0@if371       UP             5e:11:0e:40:69:3f <BROADCAST,MULTICAST,UP,LOWER_UP>
```

`-br` は、1 つの線を 1 行にまとめて出す書き方です。見るのは 2 本だけです。`lo` は自分自身へつながる線、`eth0` は外へつながる線です。`tunl0` から `ip6gre0` までは Linux が用意している予備の線で、ここでは使いません（出る数は、環境によってちがいます）。

`eth0` をくわしく見ます。

```bash
ip link show eth0
```

```text
11: eth0@if371: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP mode DEFAULT group default
    link/ether 5e:11:0e:40:69:3f brd ff:ff:ff:ff:ff:ff link-netnsid 0
```

`link/ether` のうしろが、この線の **MAC アドレス** です。`brd ff:ff:ff:ff:ff:ff` は、同じ線の全員にあてる宛先（**ブロードキャスト**）です。`mtu 1500` は、1 つのフレームに入れられる中身の大きさの上限（1500 バイト）です。

```bash
ip addr show eth0
```

```text
11: eth0@if371: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default
    link/ether 5e:11:0e:40:69:3f brd ff:ff:ff:ff:ff:ff link-netnsid 0
    inet 172.23.0.4/16 brd 172.23.255.255 scope global eth0
       valid_lft forever preferred_lft forever
```

`inet` のうしろが、この線の **IP アドレス** です。`/16` の意味は、次のレッスンで学びます。

```bash
ip route
```

```text
default via 172.23.0.1 dev eth0
172.23.0.0/16 dev eth0 proto kernel scope link src 172.23.0.4
```

これは **経路表**（routing table）です。「`172.23.0.0/16` の相手には `eth0` から直接届ける。それ以外（`default`）は `172.23.0.1` に頼む」と読みます。くわしくは 03 で学びます。

相手役の Web サーバー `web` の IP アドレスも調べておきます。

```bash
getent hosts web
```

```text
172.23.0.3      web
```

> [!NOTE]
> アドレスの数字は、あなたの画面とちがっていてかまいません。Docker が、起こすたびに割り当てます。

### パケットを捕まえる

**tcpdump** は、線を通るパケットを捕まえて見せる道具です。すべての通信をのぞけるので、管理者の力（`sudo`）が要ります。

`tcpdump` を裏で動かしたまま、`curl` で `web` のページを取ってみます。`-i eth0` は捕まえる線、`'tcp port 80'` は「TCP の 80 番ポート（Web）の通信だけ」という絞り込みです。`-n` を付けると、アドレスを名前に直さずに数字のまま出します。`timeout 5` は、5 秒たったら止める指定です。`curl -s -o /dev/null` は、ページを取って、中身は画面に出さずに捨てる指定です。

```bash
sudo timeout 5 tcpdump -i eth0 -n 'tcp port 80' &
sleep 1
curl -s -o /dev/null http://web/
wait
```

```text
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
11:30:35.494444 IP 172.23.0.4.55586 > 172.23.0.3.80: Flags [S], seq 2880549726, win 64240, options [mss 1460,sackOK,TS val 1621619670 ecr 0,nop,wscale 7], length 0
11:30:35.494486 IP 172.23.0.3.80 > 172.23.0.4.55586: Flags [S.], seq 2983682341, ack 2880549727, win 65160, options [mss 1460,sackOK,TS val 3402208246 ecr 1621619670,nop,wscale 7], length 0
11:30:35.494498 IP 172.23.0.4.55586 > 172.23.0.3.80: Flags [.], ack 1, win 502, options [nop,nop,TS val 1621619670 ecr 3402208246], length 0
11:30:35.494573 IP 172.23.0.4.55586 > 172.23.0.3.80: Flags [P.], seq 1:67, ack 1, win 502, options [nop,nop,TS val 1621619670 ecr 3402208246], length 66: HTTP: GET / HTTP/1.1
11:30:35.494594 IP 172.23.0.3.80 > 172.23.0.4.55586: Flags [.], ack 67, win 509, options [nop,nop,TS val 3402208246 ecr 1621619670], length 0
11:30:35.495547 IP 172.23.0.3.80 > 172.23.0.4.55586: Flags [P.], seq 1:238, ack 67, win 509, options [nop,nop,TS val 3402208247 ecr 1621619670], length 237: HTTP: HTTP/1.1 200 OK
……（途中を省いています）……
12 packets captured
12 packets received by filter
0 packets dropped by kernel
```

1 回ページを取るだけで、12 個ものパケットが行き来しました。1 行が 1 つのパケットで、`172.23.0.4.55586 > 172.23.0.3.80` は「`172.23.0.4` の 55586 番ポートから、`172.23.0.3` の 80 番ポートへ」と読みます。4 つ目の行に `curl` が送った `GET / HTTP/1.1` が、6 つ目の行に `web` が返した `HTTP/1.1 200 OK` が見えます。

コマンドの最後の `&` は、裏で動かす指定です。`wait` は、裏のものが終わるまで待ちます。tcpdump は止まるときに、捕まえた数を出します。手で打つときは、2 つの端末を開いて、片方で `timeout` を付けずに `sudo tcpdump -i eth0 -n 'tcp port 80'` を動かし、もう片方で `curl` を打ってもかまいません。止めるときは `Ctrl+C` を押します。

### 捕まえたパケットを保存する

`-w` を付けると、画面に出すかわりにファイル（**pcap** という形式）へ保存します。あとから何度でも読み返せます。

```bash
sudo timeout 5 tcpdump -i eth0 -n -w ~/web.pcap 'tcp port 80' &
sleep 1
curl -s -o /dev/null http://web/
wait
tcpdump -n -r ~/web.pcap -c 4
```

```text
tcpdump: listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
12 packets captured
12 packets received by filter
0 packets dropped by kernel
reading from file /home/learner/web.pcap, link-type EN10MB (Ethernet), snapshot length 262144
11:30:37.536128 IP 172.23.0.4.55600 > 172.23.0.3.80: Flags [S], seq 3305784233, win 64240, options [mss 1460,sackOK,TS val 1621621712 ecr 0,nop,wscale 7], length 0
11:30:37.536164 IP 172.23.0.3.80 > 172.23.0.4.55600: Flags [S.], seq 1813885407, ack 3305784234, win 65160, options [mss 1460,sackOK,TS val 3402210288 ecr 1621621712,nop,wscale 7], length 0
11:30:37.536172 IP 172.23.0.4.55600 > 172.23.0.3.80: Flags [.], ack 1, win 502, options [nop,nop,TS val 1621621712 ecr 3402210288], length 0
11:30:37.536266 IP 172.23.0.4.55600 > 172.23.0.3.80: Flags [P.], seq 1:67, ack 1, win 502, options [nop,nop,TS val 1621621712 ecr 3402210288], length 66: HTTP: GET / HTTP/1.1
```

`-r` でファイルを読みます。`-c 4` は、最初の 4 つだけ出す指定です。ファイルを読むだけなら、`sudo` は要りません。

### 層ごとに読む

**tshark** は、パケットを層ごとに分けて読みやすく見せる道具です。まず 1 行ずつの一覧を出します。

```bash
tshark -r ~/web.pcap
```

```text
    1   0.000000   172.23.0.4 → 172.23.0.3   TCP 74 55600 → 80 [SYN] Seq=0 Win=64240 Len=0 MSS=1460 SACK_PERM TSval=1621621712 TSecr=0 WS=128
    2   0.000036   172.23.0.3 → 172.23.0.4   TCP 74 80 → 55600 [SYN, ACK] Seq=0 Ack=1 Win=65160 Len=0 MSS=1460 SACK_PERM TSval=3402210288 TSecr=1621621712 WS=128
    3   0.000044   172.23.0.4 → 172.23.0.3   TCP 66 55600 → 80 [ACK] Seq=1 Ack=1 Win=64256 Len=0 TSval=1621621712 TSecr=3402210288
    4   0.000138   172.23.0.4 → 172.23.0.3   HTTP 132 GET / HTTP/1.1
    5   0.000170   172.23.0.3 → 172.23.0.4   TCP 66 80 → 55600 [ACK] Seq=1 Ack=67 Win=65152 Len=0 TSval=3402210288 TSecr=1621621712
    6   0.000523   172.23.0.3 → 172.23.0.4   TCP 303 HTTP/1.1 200 OK  [TCP segment of a reassembled PDU]
    7   0.000543   172.23.0.4 → 172.23.0.3   TCP 66 55600 → 80 [ACK] Seq=67 Ack=238 Win=64128 Len=0 TSval=1621621712 TSecr=3402210288
    8   0.000696   172.23.0.3 → 172.23.0.4   HTTP 266 HTTP/1.1 200 OK  (text/html)
    9   0.000712   172.23.0.4 → 172.23.0.3   TCP 66 55600 → 80 [ACK] Seq=67 Ack=438 Win=64128 Len=0 TSval=1621621713 TSecr=3402210289
   10   0.000785   172.23.0.4 → 172.23.0.3   TCP 66 55600 → 80 [FIN, ACK] Seq=67 Ack=438 Win=64128 Len=0 TSval=1621621713 TSecr=3402210289
   11   0.000877   172.23.0.3 → 172.23.0.4   TCP 66 80 → 55600 [FIN, ACK] Seq=438 Ack=68 Win=65152 Len=0 TSval=3402210289 TSecr=1621621713
   12   0.000883   172.23.0.4 → 172.23.0.3   TCP 66 55600 → 80 [ACK] Seq=68 Ack=439 Win=64128 Len=0 TSval=1621621713 TSecr=3402210289
```

4 番目が `curl` の要求、8 番目が `web` の返事（`200 OK`）です。前後の `SYN` や `FIN` は、TCP が通話を始めて終えるためのやりとりで、04 で学びます。

`-Y` で、見たいパケットだけを選べます。`curl` の要求を、層ごとにひらいて見ましょう。`-V` は全部の層をくわしく出す指定で、`grep` で各層の見出しの行だけを残します。

```bash
tshark -r ~/web.pcap -Y http.request -V | grep -E '^[A-Z]'
```

```text
Frame 4: 132 bytes on wire (1056 bits), 132 bytes captured (1056 bits)
Ethernet II, Src: 5e:11:0e:40:69:3f (5e:11:0e:40:69:3f), Dst: 4a:a9:9a:9e:51:f6 (4a:a9:9a:9e:51:f6)
Internet Protocol Version 4, Src: 172.23.0.4, Dst: 172.23.0.3
Transmission Control Protocol, Src Port: 55600, Dst Port: 80, Seq: 1, Ack: 1, Len: 66
Hypertext Transfer Protocol
```

図の封筒と同じ順に、イーサネット（`Ethernet II`）・IP（`Internet Protocol`）・TCP・HTTP と重なっています。イーサネットには MAC アドレス、IP には IP アドレス、TCP にはポート番号と、3 つの宛先が層ごとに書いてあります。

`-T fields` を使うと、知りたい値だけを取り出せます。`-E header=y` は、1 行目に項目の名前を出す指定です。

```bash
tshark -r ~/web.pcap -Y http.request -T fields -E header=y -e eth.dst -e ip.dst -e tcp.dstport
```

```text
eth.dst	ip.dst	tcp.dstport
4a:a9:9a:9e:51:f6	172.23.0.3	80
```

MAC アドレスで `web` の線へ、IP アドレスで `web` のコンピューターへ、ポート番号 80 で Web サーバーのプログラムへ、と 3 段で届けていることが分かります。

> [!TIP]
> `tshark` だけでも捕まえられます。`tshark -i eth0 -a duration:5 -w ~/five.pcap` は、5 秒たつと自分で止まります。この練習用の Linux では、`tshark` は `sudo` なしで使えます。

## ミッション：パケットを捕まえろ

指令書に書かれた秘密のページへ、`curl` で要求を送るようすを捕まえて、pcap に保存しましょう。

```bash
lab start network-01
cat ~/missions/network-01/order.txt
```

```text
🚩 ミッション network-01「パケットを捕まえろ」
   目標: 指令書 order.txt に書かれた web のページへの HTTP の要求を捕まえて、~/missions/network-01/capture.pcap に保存する
   作業場所: ~/missions/network-01
   教材: https://ihideck.github.io/tech-quest/network/01-layers/

準備ができました。できたら lab check network-01、困ったら lab hint network-01
🕵️ 指令
web サーバーの /himitsu/77fdae74.html に、HTTP の要求が届くようすを捕まえよ。
捕まえたパケットは、このフォルダの capture.pcap に保存すること。
（そのページは無いので 404 Not Found が返ってくるが、それでかまわない）
```

ページの名前は、`lab start` のたびに変わります。できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check network-01
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint network-01` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

捕まえ始めてから要求を送り、返事が届いてから止めます。順番が逆だと、何も捕まりません。

</details>

<details markdown="1">
<summary>答えの例</summary>

指令書から秘密のパスを取り出して、`path` という変数に入れます。`grep -o` は、行のうち合った部分だけを出す指定です。あとは「やってみよう」と同じ手順です。

```bash
cd ~/missions/network-01
path=$(grep -o '/himitsu/[0-9a-f]*\.html' order.txt)
sudo timeout 5 tcpdump -i eth0 -w capture.pcap 'tcp port 80' &
sleep 1
curl -s "http://web$path" >/dev/null
wait
tshark -r capture.pcap -Y http
lab check network-01
```

```text
    4   0.000050   172.23.0.4 → 172.23.0.3   HTTP 153 GET /himitsu/77fdae74.html HTTP/1.1
    6   0.000190   172.23.0.3 → 172.23.0.4   HTTP 374 HTTP/1.1 404 Not Found  (text/html)
🔍 network-01「パケットを捕まえろ」を確かめています…
✅ web の /himitsu/77fdae74.html への要求を捕まえました
✅ web からの返事（404 Not Found）も捕まえました
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| 層（TCP/IP の 4 層） | アプリケーション・トランスポート・インターネット・ネットワークインターフェース |
| カプセル化 | 層を下りるたびにヘッダーを付けること。セグメント → パケット → フレーム |
| MAC アドレス・IP アドレス・ポート番号 | となりの機械・最後の相手・相手の中のプログラム |
| `ip link`・`ip addr`・`ip route` | 線・アドレス・経路表を見る |
| `sudo tcpdump -i eth0 -n '絞り込み'` | パケットを捕まえて見る。`-w` で保存、`-r` で読む |
| `tshark -r ファイル` | 保存したパケットを読む。`-Y` で選び、`-V` で層ごとにひらく |

[つぎのレッスンへ →](02-ip-address.md)
