# 05 安全な IoT

これまで使ってきた `mqtt` は、だれでもつなげて、何でも読み書きできるブローカーでした。練習には便利ですが、本物の家や工場でこのままにすると危険です。この回で、次のことができるようになります。

- 開けっぱなしのブローカーの危うさを知る
- パスワードと ACL で、だれが何をできるかを決める
- TLS で通り道を暗号にして、パスワードを盗み見られないようにする

## しくみ

![図: sensor と viewer は、TLS で暗号にした通り道を通ってブローカーにつなぐ。ブローカーは受付でパスワードを確かめて名無しを断り、ACL の表で、sensor は sensors/# に送るだけ、viewer は読むだけと決める](images/security-layers.svg)

鍵は 3 つあります。

| 鍵 | 防ぐもの | Mosquitto の設定 |
|---|---|---|
| ① **TLS** | 通り道での盗み見と書きかえ、にせのブローカー | `listener 8883` と、`cafile`・`certfile`・`keyfile` |
| ② **認証** | なりすましと、名無し（anonymous） | `allow_anonymous false` と `password_file` |
| ③ **認可（ACL）** | 許していない読み書き | `acl_file` |

**ACL（Access Control List）** は、「だれが、どのトピックで、何をできるか」の表です。ファイルには、次のように書きます。`read` は読むだけ、`write` は送るだけ、`readwrite` は両方です。

```text
user sensor
topic write sensors/#

user viewer
topic read sensors/#
```

TLS では、ブローカーが **証明書**を見せて「わたしは localhost です」と名乗ります。証明書は、**認証局（CA）** が署名した名札です。クライアントは、信じている CA の証明書を持っていて、名札の署名と名前を確かめてからつなぎます。この回では、練習のために CA も自分で作ります。

## やってみよう

この回では、`lab` の中で自分のブローカーを動かします。`mosquitto` はブローカーそのもの、`-c` は設定ファイル、`-d` は裏で動かし続ける、という意味です。`-h` を省くと、自分のコンピューター（localhost）につなぎます。

### 開けっぱなしのブローカー

```bash
mkdir -p ~/secure
cd ~/secure
cat > lesson.conf <<'EOF'
listener 1884
allow_anonymous true
EOF
mosquitto -c lesson.conf -d
mosquitto_sub -p 1884 -t '#' -v -C 1 -W 5 &
sleep 1
mosquitto_pub -p 1884 -t home/door/set -m open
wait $!
```

```text
home/door/set open
```

名前も聞かれずに、他人の家のドアに「開けて」と送れました。`#` で購読した名無しの人には、それも全部見えています。

### パスワードを付ける

`mosquitto_passwd` で、パスワードのファイルを作ります。`-c` は新しく作る、`-b` はパスワードをコマンドに書く、という意味です。

```bash
mosquitto_passwd -c -b passwd sensor s3cret-sensor
mosquitto_passwd -b passwd viewer s3cret-viewer
cut -c 1-30 passwd
```

```text
sensor:$7$101$Ro0V9izCVywYurgB
viewer:$7$101$3+BbBMKRawZmdtJR
```

パスワードはそのまま残らず、元に戻せない形（ハッシュ）で残ります。

> [!WARNING]
> `-b` で打ったパスワードは、シェルの履歴に残ります。本物では `-b` を付けずに打ち、聞かれたときにパスワードを入れます。

### ACL を書いて、鍵をかける

ACL のファイルを作り、設定を書きかえて、ブローカーを起こし直します。`pkill -f lesson.conf` は、コマンドに `lesson.conf` を含むプロセス（さっきのブローカー）を止めます。

```bash
cat > acl <<'EOF'
user sensor
topic write sensors/#

user viewer
topic read sensors/#
EOF
chmod 600 acl
cat > lesson.conf <<'EOF'
listener 1884
allow_anonymous false
password_file /home/learner/secure/passwd
acl_file /home/learner/secure/acl
EOF
pkill -f lesson.conf
sleep 1
mosquitto -c lesson.conf -d
```

設定ファイルの中のパスは、`/` から書きます。`chmod 600` は、ACL を自分だけが読めるようにします。ほかの人にも読めると、Mosquitto が注意を出します。

### 鍵が効いているか確かめる

名無しは、つなぐところで断られます。

<!-- doctest: fails -->
```bash
mosquitto_pub -p 1884 -t sensors/room1 -m 21.5
```

```text
Connection error: Connection Refused: not authorised.
Error: The connection was refused.
```

`-u` でユーザー、`-P` でパスワードを渡すと、つなげます。sensor が送った値は、viewer に届きます。

```bash
mosquitto_sub -p 1884 -u viewer -P s3cret-viewer -t 'sensors/#' -v -C 1 -W 5 &
sleep 1
mosquitto_pub -p 1884 -u sensor -P s3cret-sensor -t sensors/room1 -m 21.5
wait $!
```

```text
sensors/room1 21.5
```

viewer は読むだけなので、送っても捨てられます。MQTT 3.1.1 では、送った人には何も知らされません。MQTT 5（`-V 5`）でつなぐと、返事で理由が分かります。

```bash
mosquitto_pub -p 1884 -u viewer -P s3cret-viewer -t sensors/room1 -m 99.9 -q 1 -V 5
```

```text
Warning: Publish 1 failed: Not authorized.
```

### パスワードを盗み見る

鍵をかけても、まだ穴があります。通り道が暗号になっていないので、パスワードがそのまま流れています。`tshark` で、つなぐときのパケット（CONNECT）をのぞいてみましょう。

```bash
tshark -i lo -f 'tcp port 1884' -d tcp.port==1884,mqtt -Y 'mqtt.msgtype == 1' -T fields -e mqtt.username -e mqtt.passwd -a duration:5 &
sleep 2
mosquitto_pub -p 1884 -u sensor -P s3cret-sensor -t sensors/room1 -m 21.6
wait $!
```

```text
Capturing on 'Loopback: lo'
sensor	s3cret-sensor
1 packet captured
```

`-i lo` は自分自身との通り道、`-d tcp.port==1884,mqtt` は「1884 番も MQTT として読む」、`-T fields -e …` は、パケットの中の決めた項目だけを出す、という意味です。ユーザー名もパスワードも、丸見えでした。

### TLS で通り道を暗号にする

まず、練習用の認証局（CA）を作ります。`ca.key` は署名に使う秘密の鍵、`ca.crt` は配ってよい CA の証明書です。

```bash
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 -keyout ca.key -out ca.crt -subj "/CN=Lab CA"
```

次に、ブローカーの鍵と、証明書の申込書（CSR）を作り、CA で署名します。`server.ext` は、名札に `localhost` という名前を書き込む指示です。

```bash
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout server.key -out server.csr -subj "/CN=localhost"
echo "subjectAltName=DNS:localhost" > server.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -extfile server.ext -out server.crt
openssl x509 -in server.crt -noout -subject -issuer
```

```text
-----
Certificate request self-signature ok
subject=CN = localhost
subject=CN = localhost
issuer=CN = Lab CA
```

`issuer=CN = Lab CA` は、「この名札は Lab CA が署名した」という意味です。8883 番で TLS を受け付けるよう、設定に足します。

```bash
cat > lesson.conf <<'EOF'
allow_anonymous false
password_file /home/learner/secure/passwd
acl_file /home/learner/secure/acl

listener 1884

listener 8883
cafile /home/learner/secure/ca.crt
certfile /home/learner/secure/server.crt
keyfile /home/learner/secure/server.key
EOF
pkill -f lesson.conf
sleep 1
mosquitto -c lesson.conf -d
```

`--cafile` で信じる CA を渡し、名札の名前と同じ `localhost` につなぎます。

```bash
mosquitto_sub -p 8883 --cafile ca.crt -h localhost -u viewer -P s3cret-viewer -t 'sensors/#' -v -C 1 -W 5 &
sleep 1
mosquitto_pub -p 8883 --cafile ca.crt -h localhost -u sensor -P s3cret-sensor -t sensors/room1 -m 21.7
wait $!
```

```text
sensors/room1 21.7
```

もう一度のぞいてみます。今度は、中身は `Application Data`（暗号の中身）としか見えません。

```bash
tshark -i lo -f 'tcp port 8883' -Y tls -a duration:5 &
sleep 2
mosquitto_pub -p 8883 --cafile ca.crt -h localhost -u sensor -P s3cret-sensor -t sensors/room1 -m 21.8
wait $!
```

```text
Capturing on 'Loopback: lo'
    4 0.001385000          ::1 → ::1          TLSv1 397 Client Hello (SNI=localhost)
    6 0.001637583          ::1 → ::1          TLSv1.3 1228 Server Hello, Change Cipher Spec, Application Data, Application Data, Application Data, Application Data
    8 0.002046083          ::1 → ::1          TLSv1.3 166 Change Cipher Spec, Application Data
    9 0.002082958          ::1 → ::1          TLSv1.3 357 Application Data
   10 0.002113708          ::1 → ::1          TLSv1.3 145 Application Data
   11 0.002115583          ::1 → ::1          TLSv1.3 357 Application Data
   13 0.043214291          ::1 → ::1          TLSv1.3 112 Application Data
   15 0.043432083          ::1 → ::1          TLSv1.3 129 Application Data
   16 0.043554333          ::1 → ::1          TLSv1.3 134 Application Data, Application Data
   17 0.043582208          ::1 → ::1          TLSv1.3 110 Application Data
10 packets captured
```

名札の名前とちがう名前でつなぐと、クライアントが断ります。にせのブローカーにつながないための確かめです。`-d` は、くわしいことを出す印です。

<!-- doctest: fails -->
```bash
mosquitto_pub -p 8883 --cafile ca.crt -h 127.0.0.1 -u sensor -P s3cret-sensor -t sensors/room1 -m 21.9 -d
```

```text
Error: Protocol error
Client null sending CONNECT
Error: host name verification failed.
OpenSSL Error[0]: error:0A000086:SSL routines::certificate verify failed
```

試し終わったら、ブローカーを止めます。

```bash
pkill -f lesson.conf
```

## ミッション：鍵をかけたブローカー

センサーのデータを集めるブローカーを、1885 番で立ち上げます。ユーザーのパスワードは `~/missions/iot-05/accounts.txt` にあり、始めるたびに変わります。

- 名無しは断る
- `sensor` は `sensors/#` に送るだけ（読めない）
- `viewer` は `sensors/#` を読むだけ（送れない）

設定のファイルは、`~/missions/iot-05` に作ります。採点では、名無し・`sensor`・`viewer` で実際につなぎ、だれのメッセージがだれに届くかを確かめます。

```bash
lab start iot-05
cat ~/missions/iot-05/accounts.txt
```

```text
sensor 3f9a1c0b7e2d
viewer a71c44e0b9f3
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check iot-05
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-05` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

「やってみよう」の `passwd`・`acl`・`lesson.conf` と同じものを、ポートとパスワードを変えて作ります。設定を直したら、ブローカーを止めてから起こし直します。

</details>

<details markdown="1">
<summary>答えの例</summary>

`accounts.txt` から、ユーザーごとのパスワードを取り出して使います。`grep '^sensor '` は `sensor ` で始まる行を、`cut -d ' ' -f 2` は空白で区切った 2 つ目を取り出します。

```bash
cd ~/missions/iot-05
mosquitto_passwd -c -b passwd sensor "$(grep '^sensor ' accounts.txt | cut -d ' ' -f 2)"
mosquitto_passwd -b passwd viewer "$(grep '^viewer ' accounts.txt | cut -d ' ' -f 2)"
cat > acl <<'EOF'
user sensor
topic write sensors/#

user viewer
topic read sensors/#
EOF
chmod 600 acl
cat > mosquitto.conf <<'EOF'
listener 1885
allow_anonymous false
password_file /home/learner/missions/iot-05/passwd
acl_file /home/learner/missions/iot-05/acl
EOF
mosquitto -c mosquitto.conf -d
lab check iot-05
```

</details>

## まとめ

| コマンドや設定 | 意味 |
|---|---|
| `mosquitto -c 設定 -d` | 設定ファイルでブローカーを起こし、裏で動かし続ける |
| `allow_anonymous false` | 名無しを断る |
| `mosquitto_passwd -c passwd ユーザー` | パスワードのファイルを作る。2 人目からは `-c` を付けない |
| `password_file`・`acl_file` | パスワードのファイルと ACL を使う |
| `topic read`・`topic write` | ACL で、読むだけ・送るだけを許す |
| `-u`・`-P` | ユーザーとパスワードでつなぐ |
| `openssl req -x509`・`openssl x509 -req` | CA を作る・CA で証明書に署名する |
| `--cafile` | 信じる CA の証明書を渡して、TLS でつなぐ |

[ボス戦へ →](boss.md)
