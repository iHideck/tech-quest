# 04 プロセスとシグナル

動いているプログラムを、プロセスと呼びます。サーバーが重い、止まらない、というときに、まず見るのがプロセスです。この回で、次のことができるようになります。

- 動いているプロセスを `ps` と `top` で見る
- シグナルを送って、プロセスを終わらせたり、合図を送ったりする
- `&` と `jobs` で、コマンドを裏で動かす

## しくみ

### プロセスには、番号と親がある

- **プロセス**は、動いているプログラムです。同じプログラムを 2 回動かすと、プロセスが 2 つできます
- プロセスには、1 つずつ **PID**（プロセスの番号）があります
- プロセスは、ほかのプロセスから生まれます。生んだ側を親と呼び、親の PID を **PPID** と呼びます
- シェルで打ったコマンドの親は、そのシェルです

### シグナルは、プロセスへの合図

**シグナル**は、プロセスに送る短い合図です。`kill` コマンドや、`Ctrl+C` のキーで送ります。よく使うのは、次の 4 つです。

![図: TERM（15）は kill で送る「終わってください」、INT（2）は Ctrl+C で送る「中断してください」、HUP（1）は「ターミナルが切れました」。この 3 つはプロセスの受け止め口（trap）に届き、プロセスがどうするかを決められる。KILL（9）だけは受け止め口を通らず、カーネルがその場で終わらせる](images/signals.svg)

TERM・INT・HUP は、プロセスが受け止めて、どうするかを決められます。KILL だけは受け止められません。カーネルが、その場でプロセスを終わらせます。

## やってみよう

### 自分のプロセスを見る（ps）

```bash
ps
```

```text
  PID TTY          TIME CMD
   17 pts/0    00:00:00 bash
   29 pts/0    00:00:00 ps
```

`ps` は、今のターミナルで動いているプロセスを出します。あなたのシェル（`bash`）と、`ps` 自身が見えます。`TTY` の列は、プロセスがつながっているターミナルです。

### すべてのプロセスを見る（ps aux）

`ps aux` は、ほかの人のものもふくめて、すべてのプロセスを出します。

```bash
ps aux | head -4
```

```text
USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
learner      1  0.0  0.0    864   468 ?        Ss   11:36   0:00 /sbin/docker-init -- sleep infinity
learner      7  0.0  0.0   2700  1624 ?        S    11:36   0:00 sleep infinity
learner     17  0.0  0.0   4464  3252 pts/0    Ss   11:36   0:00 bash
```

| 列 | 意味 |
|---|---|
| `USER` | 持ち主 |
| `PID` | プロセスの番号 |
| `%CPU` | 起きてから今までに、CPU を使った時間の割合 |
| `%MEM` | メモリを使っている割合 |
| `STAT` | 様子。1 文字目の `R` は動いている、`S` は待っている、`T` は一時停止している、`Z` は終わったのに片付けを待っている。2 文字目からは細かい印 |
| `COMMAND` | 動かしたコマンド |

`-o` を付けると、見たい列だけを選べます。

```bash
ps -o pid,ppid,comm
```

```text
  PID  PPID COMMAND
   17     0 bash
   32    17 ps
```

`ps` の PPID が、`bash` の PID と同じです。`ps` の親は、あなたのシェルです。`bash` の PPID が `0` なのは、コンテナの外から入ってきたシェルの親が、コンテナの中からは見えないからです。

### 裏で動かす（&・jobs・fg・bg）

コマンドの後ろに `&` を付けると、裏（**バックグラウンド**）で動きます。終わるのを待たずに、次のコマンドを打てます。`sleep 300` は、300 秒なにもせずに待つコマンドです。

```bash
sleep 300 &
jobs
```

```text
[1]+  Running                 sleep 300 &
```

`jobs` は、裏で動いている仕事（**ジョブ**）を出します。`[1]` はジョブの番号で、`kill %1` のように、PID のかわりに使えます。`kill` は、プロセスに合図を送って終わらせるコマンドです（くわしくは、このあとの「シグナルを送る」で）。

```bash
kill %1
```

`$!` は、最後に裏に回したプロセスの PID に置きかわる記号です。このあとの例では、`kill $!` で終わらせます。

前で動いているコマンドを、あとから裏に回すこともできます。`sleep 300` を打ってから、`Ctrl+Z` を押してみましょう。

<!-- doctest: skip -->
```bash
sleep 300
```

```text
^Z
[1]+  Stopped                 sleep 300
```

`Ctrl+Z` は、前で動いているコマンドを一時停止します。一時停止したジョブは、`bg` で裏で動かし直せます。`fg` で前に戻すこともできます。前に戻したら、`Ctrl+C` で終わらせます。

<!-- doctest: skip -->
```bash
bg
fg
```

```text
[1]+ sleep 300 &
sleep 300
^C
```

### 親子の木を見る（pstree）

`pstree -p` は、親子のつながりを木の形で出します。`$$` は、今のシェルの PID に置きかわる記号です。

```bash
sleep 100 &
pstree -p $$
kill $!
```

```text
bash(17)─┬─pstree(35)
         └─sleep(34)
```

`sleep` と `pstree` が、`bash` の子になっています。`pstree -p` だけを打つと、PID 1 のプロセスから下の木が出ます。

### CPU を食っているものを探す（top）

`top` は、プロセスの様子を、数秒ごとに描き直して見せます。

<!-- doctest: skip -->
```bash
top
```

| キー | すること |
|---|---|
| `P` | CPU を多く使っている順に並べる |
| `M` | メモリを多く使っている順に並べる |
| `q` | 閉じる |

わざと CPU を食うプロセスを作って、探してみます。`yes` は、`y` を休みなく出し続けるコマンドです。出力は `/dev/null` に捨てます。

```bash
yes > /dev/null &
sleep 1
ps -o pid,%cpu,comm --sort=-%cpu | head -3
kill $!
```

```text
  PID %CPU COMMAND
   36 99.0 yes
   17  0.0 bash
```

`--sort=-%cpu` は「%CPU の大きい順に並べる」です。`yes` が、1 つの CPU のほとんど（100% 近く）を使っています。

### シグナルを送る（kill）

シグナルを受けたときに、何をするかを見せるスクリプトを作ります。`trap '<コマンド>' <シグナル>` は「そのシグナルを受けたら、このコマンドを動かす」という決まりです。

```bash
mkdir -p ~/proc
cd ~/proc
cat > worker.sh <<'EOF'
#!/bin/bash
trap 'echo "HUP を受けた: 設定を読み直します"' HUP
trap 'echo "TERM を受けた: 片付けて終わります"; exit 0' TERM
trap 'echo "INT を受けた: 中断します"; exit 130' INT
echo "仕事を始めます（PID $$）"
while true; do sleep 1; done
EOF
chmod +x worker.sh
```

`while true; do sleep 1; done` は、1 秒休むのを、ずっとくり返します。裏で動かして、HUP と TERM を送ります。出力は `worker.log` に書かせます。

```bash
./worker.sh > worker.log &
sleep 1
kill -HUP $!
sleep 2
kill $!
sleep 2
cat worker.log
```

```text
仕事を始めます（PID 27）
HUP を受けた: 設定を読み直します
TERM を受けた: 片付けて終わります
```

`kill` は、シグナルの名前を書かないと TERM を送ります。`worker.sh` は、HUP を受けても動き続け、TERM を受けて片付けてから終わりました。

今度は、TERM を受けても終わらない、がんこなスクリプトです。

```bash
cat > stubborn.sh <<'EOF'
#!/bin/bash
trap 'echo "TERM なんて聞かないぞ"' TERM
while true; do sleep 1; done
EOF
chmod +x stubborn.sh
./stubborn.sh > stubborn.log &
sleep 1
kill $!
sleep 2
jobs
cat stubborn.log
```

```text
[1]+  Running                 ./stubborn.sh > stubborn.log &
TERM なんて聞かないぞ
```

TERM を断って、まだ動いています。KILL を送ります。

```bash
kill -KILL $!
sleep 1
jobs
```

```text
[1]+  Killed                  ./stubborn.sh > stubborn.log
```

KILL は断れないので、終わりました。

> [!TIP]
> 終わらせるときは、まず TERM を送ります。片付けの機会をあげるためです。TERM で終わらないときだけ、KILL を使います。

INT は、前で動いているコマンドに `Ctrl+C` で送ります。`./worker.sh` を前で動かして、`Ctrl+C` を押してみましょう。

<!-- doctest: skip -->
```bash
./worker.sh
```

```text
仕事を始めます（PID 2481）
^CINT を受けた: 中断します
```

シグナルの番号と名前は、`kill -l` で見られます。

```bash
kill -l | head -3
```

```text
 1) SIGHUP	 2) SIGINT	 3) SIGQUIT	 4) SIGILL	 5) SIGTRAP
 6) SIGABRT	 7) SIGBUS	 8) SIGFPE	 9) SIGKILL	10) SIGUSR1
11) SIGSEGV	12) SIGUSR2	13) SIGPIPE	14) SIGALRM	15) SIGTERM
```

### /proc をのぞく

**/proc** は、カーネルが、プロセスの様子を見せるための特別なフォルダです。PID ごとにフォルダがあります。`ps` も、ここを読んで表を作っています。

```bash
head -9 /proc/$$/status
```

```text
Name:	bash
Umask:	0022
State:	S (sleeping)
Tgid:	17
Ngid:	0
Pid:	17
PPid:	0
TracerPid:	0
Uid:	1000	1000	1000	1000
```

`Name` は名前、`State` は様子、`PPid` は親の PID です。コンテナの外から入ったシェルなので、`PPid` は `0` です。

```bash
cat /proc/loadavg
```

```text
0.86 1.22 1.15 1/481 50
```

最初の 3 つの数は、1 分・5 分・15 分の平均の忙しさ（**ロードアベレージ**）です。CPU で動いているか動く順番を待っているプロセスと、ディスクを待っているプロセスが多いほど、大きくなります。

## ミッション：暴走プロセスを止めろ

サーバーで、5 つの仕事のプロセスが動いています。そのうち 1 つが暴走して、CPU を食い続けています。暴走したプロセスだけを終わらせましょう。ほかの 4 つは、大事な仕事の途中なので、終わらせてはいけません。

```bash
lab start linux-04
```

どれが暴走するかは、`lab start` のたびに変わります。できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check linux-04
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint linux-04` で、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`ps -u learner -o pid,%cpu,comm --sort=-%cpu | head` で、CPU を多く使っている順に並べましょう。`top` でも見られます。

</details>

<details markdown="1">
<summary>答えの例</summary>

`-u learner` は「learner のプロセスだけ」です。CPU を多く使っている順に並べます。

```bash
ps -u learner -o pid,%cpu,comm --sort=-%cpu | head -4
```

```text
  PID %CPU COMMAND
   72 31.0 reporter
    1  0.0 docker-init
    7  0.0 sleep
```

いちばん上が暴走です。まず TERM を送ります。`pid=$(…)` は、`( )` の中のコマンドが出した PID を、`pid` という入れ物（変数）に入れます。`-o pid=` のように `=` を付けると、見出しの行（`PID`）が出ません。

```bash
pid=$(ps -u learner -o pid= --sort=-%cpu | head -1)
kill $pid
sleep 2
ps -p $pid -o pid,stat,comm
```

`ps -p` は、PID を決めて出します。まだ動いていたら、TERM を断っています。KILL で終わらせます。

```bash
kill -KILL $pid
sleep 1
lab check linux-04
```

</details>

## まとめ

| コマンドと記号 | すること |
|---|---|
| `ps` `ps aux` | 自分のターミナルの・すべてのプロセスを出す |
| `ps -o pid,%cpu,comm --sort=-%cpu` | 列を選び、CPU の大きい順に並べる |
| `pstree -p` | 親子の木を出す |
| `top` | 様子を描き直し続ける（`P` CPU 順、`q` 閉じる） |
| `&` `jobs` `fg` `bg` | 裏で動かす・ジョブを見る・前に戻す・裏で動かし直す |
| `kill`（`-HUP` `-KILL`） | シグナルを送る（何も書かないと TERM） |
| `Ctrl+C` `Ctrl+Z` | 前のコマンドに INT を送る・一時停止する |
| `/proc` | カーネルが見せる、プロセスの様子 |

[つぎのレッスンへ →](05-scripts.md)
