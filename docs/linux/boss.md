# ボス戦：サーバーの不調を直せ

町の小さなお茶屋さんが、Web のお店を開いています。ところが今朝から、お店が開きません。店長から連絡が来ました。

> 「いつものように `/srv/shop/start.sh` を打っても、お店が開かないんです。本日のおすすめを早く載せたいのに……。直して、開店させてください！」

このコースで覚えたことを全部使って、お店を開けましょう。

## お店のしくみ

![図: start.sh は、ログを書く、設定ファイル shop.conf を読む、ポートで待つ、の順に仕事をして、お店を開く。どこかでつまずくと、エラーの文を出して止まる。/srv/shop には start.sh・shop.conf・logs・public がある](images/boss-shop.svg)

`start.sh` は、図の順に仕事をします。どこかでつまずくと、エラーの文を出して止まります。エラーの文が、どこでつまずいたかを教えてくれます。

- **ポート**は、1 台のコンピューターの中で、話す相手のプログラムを見分ける番号です。Web のお店は、決めたポートでお客さんを待ちます。1 つのポートで待てるプログラムは、1 つだけです
- `127.0.0.1` は、自分自身のコンピューターを指す IP アドレスです。`http://127.0.0.1:8000/` は「自分のコンピューターの、ポート 8000 で待っているお店」という意味です

## ミッション：サーバーの不調を直せ

```bash
lab start linux-boss
cd /srv/shop
```

まず、店長と同じように打ってみます。

<!-- doctest: fails -->
```bash
./start.sh
```

```text
./start.sh: line 6: echo: write error: No space left on device
```

エラーの文を読んで 1 つ直したら、もう一度 `./start.sh` を打ちます。不調は 1 つとは限りません。クリアの条件は 2 つです。

1. `./start.sh` で開店し、`curl http://127.0.0.1:<ポート>/` で「本日のおすすめ」が出る
2. 設定ファイル `shop.conf` の中身は変えない（直すのは権限だけ）

ポートの番号と、本日のおすすめは、`lab start` のたびに変わります。できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check linux-boss
```

> [!TIP]
> `lab reset linux-boss` で最初からやり直したあとは、`cd /srv/shop` で入り直しましょう。お店のディスクを作り直すので、前の `/srv/shop` は使えなくなります。

### 使う道具

これまでのレッスンの道具だけで解けます。

| コマンド | すること | 出てきた回 |
|---|---|---|
| `ls -l` `rm` | 中身を詳しく見る・消す | [01](01-shell.md) |
| `grep` `cut` | 行を拾う・欄を切り出す | [02](02-text.md) |
| `chown` `sudo` | 持ち主を変える・root の力を借りる | [03](03-permissions.md) |
| `ps aux` `pstree -p` `kill` | プロセスを見る・親子を見る・終わらせる | [04](04-processes.md) |
| `./start.sh` | スクリプトを動かす | [05](05-scripts.md) |

次の 3 つは、このボス戦で初めて出てくる、あると便利な道具です。

| コマンド | すること |
|---|---|
| `df -h <場所>` | ディスクの大きさと空きを、読みやすい単位で出す |
| `ls -lh` | `ls -l` の大きさを、K や M の単位で出す |
| `curl -s <URL>` | Web のページを取ってきて出す。`-s` は途中の様子を出さない印 |

<details markdown="1">
<summary>ヒント 1</summary>

`./start.sh` のエラーの文の、最後のほうを読みます。`No space left on device` は「ディスクに空きがない」、`Permission denied` は「権限がない」、`Address already in use` は「ポートをほかのプロセスが使っている」という意味です。

</details>

<details markdown="1">
<summary>ヒント 2</summary>

ディスクは `df -h /srv/shop` と `ls -lh logs`、権限は `ls -l shop.conf` で調べます。ポートの番号は `shop.conf` に書いてあります。そのポートを使っているプロセスは、`ps aux | grep <ポート>` で探せます。

</details>

<details markdown="1">
<summary>ヒント 3</summary>

ポートをふさぐプロセスは、終わらせても生き返ります。`pstree -p` で親を探し、親から終わらせましょう。持ち主が root なので、`sudo kill` が要ります。

</details>

<details markdown="1">
<summary>答えの例</summary>

**1 つ目の不調：ディスクがいっぱい。** `No space left on device` が出たので、ディスクの空きと、大きなファイルを調べます。

```bash
cd /srv/shop
df -h /srv/shop
ls -lh logs
```

```text
Filesystem      Size  Used Avail Use% Mounted on
shop            8.0M  8.0M     0 100% /srv/shop
total 8.0M
-rw-r--r-- 1 learner learner    0 Nov 29 11:46 app.log
-rw-r--r-- 1 learner learner 8.0M Nov 29 11:46 debug.log
```

デバッグのログが、ディスクを全部使っていました。要らないログなので消して、もう一度打ちます。

```bash
rm logs/debug.log
```

<!-- doctest: fails -->
```bash
./start.sh
```

```text
grep: shop.conf: Permission denied
```

**2 つ目の不調：設定ファイルの権限。** `shop.conf` を読めません。持ち主と権限を見ます。

```bash
ls -l shop.conf
```

```text
-rw------- 1 root root 105 Nov 29 11:46 shop.conf
```

持ち主が `root` で、`rw-------` なので、お店（learner）は読めません。持ち主を learner に戻して、もう一度打ちます。

```bash
sudo chown learner:learner shop.conf
```

<!-- doctest: fails -->
```bash
./start.sh
```

```text
開店できませんでした。logs/app.log の終わり:
    self.socket.bind(self.server_address)
OSError: [Errno 98] Address already in use
```

**3 つ目の不調：ポートをふさぐプロセス。** お店のポートを、ほかのプロセスが使っています。ポートの番号を調べて、そのページを見てみます。

```bash
grep port shop.conf
port=$(grep '^port=' shop.conf | cut -d= -f2)
curl -s http://127.0.0.1:$port/
```

```text
port=8261
<!doctype html>
<meta charset="utf-8">
<title>メンテナンス中</title>
<h1>🚧 メンテナンス中</h1>
<p>古いお店のページです</p>
```

古いお店が、メンテナンス中のページを出していました。そのポートを使っているプロセスを探します。

```bash
ps aux | grep $port
pstree -p
```

```text
root        46  0.0  0.0   4464  3076 ?        Ss   11:46   0:00 /bin/bash /usr/local/sbin/old-shop-keeper 8261 /opt/old-shop
root        48  2.0  0.4 100588 19000 ?        S    11:46   0:00 python3 -m http.server 8261 --bind 127.0.0.1 --directory /opt/old-shop
learner    107  0.0  0.0   3556  1868 ?        S    11:46   0:00 grep 8261
docker-init(1)─┬─old-shop-keeper(46)───python3(48)
               └─sleep(7)
```

古いお店（`python3`）の親は、`old-shop-keeper`（見張り係）です。子だけを終わらせると、どうなるでしょう。`ps -C 名前` は名前でプロセスを選び、`--ppid PID` は親の PID で選ぶ印です。`-o pid=` は、見出しの行を出さずに PID だけを出します。

```bash
keeper=$(ps -o pid= -C old-shop-keeper)
old=$(ps -o pid= --ppid $keeper)
echo "見張り係" $keeper "古いお店" $old
sudo kill $old
sleep 2
ps -o pid,comm --ppid $keeper
```

```text
見張り係 46 古いお店 48
  PID COMMAND
  117 python3
```

PID の変わった `python3` が、また動いています。見張り係が、すぐに起こし直したのです。親から終わらせましょう。

```bash
old=$(ps -o pid= --ppid $keeper)
sudo kill $keeper
sudo kill $old
./start.sh
curl -s http://127.0.0.1:$port/
```

```text
開店しました: http://127.0.0.1:8261/
<!doctype html>
<meta charset="utf-8">
<title>小さなお茶屋</title>
<h1>🍵 小さなお茶屋</h1>
<p>本日のおすすめは 和紅茶（合言葉 15f5c8）</p>
```

開店しました。採点します。

```bash
lab check linux-boss
```

</details>

## コースを終えたら

おつかれさまでした。このコースで、ファイル・テキスト・権限・プロセス・スクリプトを、自分の手で扱えるようになりました。このボス戦では、エラーの文を読み、調べ、1 つずつ直しました。サーバーの不調に出会ったら、同じ順で追いかけてみましょう。

[遊べる図で、パイプラインを組み立てる →](playground.md)
