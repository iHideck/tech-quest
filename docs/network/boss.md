# ボス戦：つながらない！を解決せよ

月曜の朝、情報システム部のあなたの電話が鳴りました。「社内の API が使えない！」。小さな社内ネットワークのどこかが、いくつも壊れているようです。これまでに覚えたことを使って、下の層から順に切り分け、すべて直しましょう。

## 場面

![図: 社内ネットワークの正しい姿。desk（192.168.50.10/24）は lan の線で gate（192.168.50.1/24）につながり、gate は srv の線で api（10.99.0.20/24）につながる。gate はルーターと DNS サーバーを兼ね、api は 8080 番で API を出す。desk は curl http://api.corp:8080/status で API を呼ぶ](images/boss-office.svg)

| 機械 | 役目 | 正しい設定 |
|---|---|---|
| desk | 社員の PC | `192.168.50.10/24`。ゲートウェイと DNS サーバーは gate（`192.168.50.1`） |
| gate | ルーターと DNS サーバー | `192.168.50.1/24` と `10.99.0.1/24`。DNS の設定は `gate-dns.conf` |
| api | API サーバー | `10.99.0.20/24`。ゲートウェイは gate（`10.99.0.1`）。8080 番で API を出す |

desk で `curl http://api.corp:8080/status` を打つと、API の返事（JSON という形の文字）が返ってくるはずです。

## 切り分けのしかた

つながらないときは、下の層から 1 つずつ確かめます。どこまで届いて、どこで止まっているかが分かれば、直す場所が分かります。

| 順 | 確かめること | 使うコマンド | 学んだ回 |
|---|---|---|---|
| 1 | 自分のアドレス・マスク・経路表は正しいか | `ip addr`・`ip route`・`ipcalc` | [02](02-ip-address.md)・[03](03-routing.md) |
| 2 | ゲートウェイに届くか | `ping` | [02](02-ip-address.md) |
| 3 | 相手のサーバーに届くか。届かないなら、どこで止まるか | `ping`・`tcpdump`・`ip route` | [03](03-routing.md) |
| 4 | 相手のポートにつながるか | `nc -z`・`ss`・`iptables -L` | [03](03-routing.md)・[04](04-tcp-udp.md) |
| 5 | 名前は正しいアドレスに直るか | `dig` | [05](05-dns-http.md) |
| 6 | アプリの返事は正しいか | `curl` | [05](05-dns-http.md) |

> [!TIP]
> つなごうとして `Connection refused` が返るのは、相手まで届いたのに、そのポートでだれも待っていないときです（RST）。何も返らずに待たされるのは、途中で捨てられているときです。

## ミッション：つながらない！を解決せよ

```bash
lab start network-boss
cat ~/missions/network-boss/order.txt
```

```text
🚩 ミッション network-boss「つながらない！を解決せよ」
   目標: 社内ネットワークの故障をすべて直して、desk から curl http://api.corp:8080/status の返事が取れるようにする
   作業場所: ~/missions/network-boss
   教材: https://ihideck.github.io/tech-quest/network/boss/

準備ができました。できたら lab check network-boss、困ったら lab hint network-boss
🚨 緊急
月曜の朝、社員の PC（desk）から、社内の API が使えなくなった。
desk で curl http://api.corp:8080/status を打っても、返事が来ない。

社内ネットワークの正しい姿:
  desk ──（192.168.50.0/24）── gate ──（10.99.0.0/24）── api
  desk  192.168.50.10/24。ゲートウェイと DNS サーバーは gate（192.168.50.1）
  gate  192.168.50.1/24 と 10.99.0.1/24。ルーターと DNS サーバーを兼ねる
  api   10.99.0.20/24。ゲートウェイは gate（10.99.0.1）。8080 番で API を出す
  gate の DNS の設定は、このフォルダの gate-dns.conf

故障は 1 か所とは限らない。下の層から順に切り分けて、すべて直せ。
desk で curl http://api.corp:8080/status の返事が取れればクリア。
```

まず、困っている人と同じことを desk で打ってみます。`-sS` は、進み具合を隠して、エラーだけ出す指定です。

<!-- doctest: fails -->
```bash
sudo ip netns exec desk curl -sS --max-time 5 http://api.corp:8080/status
```

```text
curl: (6) Could not resolve host: api.corp
```

名前さえ引けません。でも、名前の問題とは限りません。下の層から順に確かめましょう。採点は、いつでも何度でも打てます。採点は、どこで止まっているかを 1 行で教えてくれます。

<!-- doctest: fails -->
```bash
lab check network-boss
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint network-boss` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

まず desk のアドレスと経路（`sudo ip -n desk addr`・`sudo ip -n desk route`）を、上の表と見比べましょう。`ipcalc` で、ゲートウェイが同じサブネットに入っているかも確かめます。

</details>

<details markdown="1">
<summary>答えの例</summary>

故障は 4 つありました。下の層から順に見つけて直します。

**1. desk のマスクがちがう。** desk のアドレスと経路表を見ます。

```bash
cd ~/missions/network-boss
sudo ip -n desk -4 addr show dev eth0
sudo ip -n desk route
ipcalc -b 192.168.50.10/29
```

```text
11: eth0@if11: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc noqueue state UP group default qlen 1000 link-netns gate
    inet 192.168.50.10/29 scope global eth0
       valid_lft forever preferred_lft forever
192.168.50.8/29 dev eth0 proto kernel scope link src 192.168.50.10
Address:   192.168.50.10
Netmask:   255.255.255.248 = 29
Wildcard:  0.0.0.7
=>
Network:   192.168.50.8/29
HostMin:   192.168.50.9
HostMax:   192.168.50.14
Broadcast: 192.168.50.15
Hosts/Net: 6                     Class C, Private Internet
```

マスクが `/24` ではなく `/29` です。`/29` だとサブネットは `192.168.50.8`〜`192.168.50.15` になり、ゲートウェイの `192.168.50.1` は外に出てしまいます。だからデフォルトゲートウェイも決められず、経路表に `default` がありません。マスクを直して、デフォルトゲートウェイを足します。

```bash
sudo ip -n desk addr del 192.168.50.10/29 dev eth0
sudo ip -n desk addr add 192.168.50.10/24 dev eth0
sudo ip -n desk route add default via 192.168.50.1
sudo ip netns exec desk ping -c 1 192.168.50.1
```

**2. api に帰りの道が無い。** gate には届くようになりました。api はどうでしょう。api の線で待ちかまえてから、ping を送ります。

```bash
sudo ip netns exec api timeout 5 tcpdump -i eth0 -n -c 2 icmp &
sleep 1
```

<!-- doctest: fails -->
```bash
sudo ip netns exec desk ping -c 2 -W 1 10.99.0.20
```

```bash
wait
sudo ip -n api route
```

```text
11:56:01.412894 IP 192.168.50.10 > 10.99.0.20: ICMP echo request, id 103, seq 1, length 64
11:56:02.437514 IP 192.168.50.10 > 10.99.0.20: ICMP echo request, id 103, seq 2, length 64
2 packets captured
2 packets received by filter
0 packets dropped by kernel
10.99.0.0/24 dev eth0 proto kernel scope link src 10.99.0.20
```

ping は api まで届いているのに、返事が出ていません。api の経路表には、desk のネットワークへ帰る道がありません。03 の osaka と同じです。

```bash
sudo ip -n api route add default via 10.99.0.1
sudo ip netns exec desk ping -c 1 10.99.0.20
```

**3. gate が 8080 番を捨てている。** ping は届くようになりました。API のポートにつながるかを確かめます。`-w 3` は、3 秒待ってあきらめる指定です。

<!-- doctest: fails -->
```bash
sudo ip netns exec desk nc -z -v -w 3 10.99.0.20 8080
```

```text
nc: connect to 10.99.0.20 port 8080 (tcp) timed out: Operation now in progress
```

`Connection refused` ではなく、待たされたあげくの `timed out` です。途中で捨てられている印です。api では、ちゃんと 8080 番で待っています。

```bash
sudo ip netns exec api ss -tln
sudo ip netns exec gate iptables -L FORWARD -n --line-numbers
```

```text
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      5         10.99.0.20:8080      0.0.0.0:*
Chain FORWARD (policy ACCEPT)
num  target     prot opt source               destination
1    DROP       6    --  0.0.0.0/0            0.0.0.0/0            tcp dpt:8080
```

gate のファイアウォールに、8080 番（`tcp dpt:8080`）を捨てる決まりがありました。1 番の決まりを消します。

```bash
sudo ip netns exec gate iptables -D FORWARD 1
sudo ip netns exec desk nc -z -v -w 3 10.99.0.20 8080
```

**4. DNS の記録がちがう。** ポートにはつながるようになりました。最後に名前です。

```bash
sudo ip netns exec desk dig +short api.corp
grep ^address gate-dns.conf
```

```text
10.99.0.2
address=/api.corp/10.99.0.2
```

DNS が `10.99.0.20` ではなく `10.99.0.2` と答えています。gate-dns.conf を直して、dnsmasq を起こし直します。

```bash
sed -i 's|^address=/api.corp/.*|address=/api.corp/10.99.0.20|' gate-dns.conf
sudo kill "$(cat gate-dns.pid)"
sleep 1
sudo ip netns exec gate dnsmasq -C gate-dns.conf
sudo ip netns exec desk curl -s http://api.corp:8080/status
lab check network-boss
```

```text
{"service": "api", "status": "ok", "word": "2b5f082a"}
🔍 network-boss「つながらない！を解決せよ」を確かめています…
✅ desk から gate に届きます
✅ desk から API サーバーに届き、8080 番につながります
✅ DNS は api.corp を 10.99.0.20 と答えます
✅ desk で curl http://api.corp:8080/status の返事が取れました: {"service": "api", "status": "ok", "word": "2b5f082a"}
```

</details>

## ふりかえり

| 故障 | 見つけ方 | 直し方 | 学んだ回 |
|---|---|---|---|
| desk のマスクが `/29` | `ip addr` と `ipcalc` で、ゲートウェイがサブネットの外だと分かる | アドレスを `/24` で付け直し、デフォルトゲートウェイを足す | 02・03 |
| api に帰りの道が無い | api の tcpdump に、行きの ping だけが見える | api にデフォルトゲートウェイを足す | 03 |
| gate のファイアウォール | `nc -z` が `timed out` になり、`iptables -L` に DROP がある | `iptables -D` で決まりを消す | 03・04 |
| DNS の記録がちがう | `dig` の答えが、api のアドレスとちがう | dnsmasq の設定を直して起こし直す | 05 |

おめでとうございます。これで、TCP/IP ネットワークのコースは全部クリアです。[パケットの旅](playground.md)で、1 つのページが届くまでの旅を、もう一度ながめてみましょう。
