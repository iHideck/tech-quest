# 05 シェルスクリプトで自動化

毎日打つコマンドは、ファイルにまとめておけば、1 回で動かせます。このファイルを、**シェルスクリプト**と呼びます。この回で、次のことができるようになります。

- 引数を受け取り、条件で分かれるスクリプトを書く
- 終了コードで、うまくいったかどうかを伝える
- 決まった時刻にスクリプトを動かす（cron）

## しくみ

シェルスクリプトは、シェルに打つコマンドを、上から順に並べたファイルです。そこに、変数・条件・くり返しを足すと、決まった仕事を任せられます。

![図: 10 行のシェルスクリプト。1 行目のシバンで bash を選び、2 行目で 1 つ目の引数を変数 dir に入れる。3〜6 行目の if で、フォルダが無ければ標準エラーに知らせて終了コード 1 で終わる。7〜9 行目の for で .log のファイルごとに行の数を出し、10 行目で終了コード 0 で終わる](images/script-anatomy.svg)

**終了コード**は、コマンドが終わるときに残す数です。0 は「うまくいった」、0 以外は「うまくいかなかった」を表します。人は画面の文字を読みますが、ほかのプログラムは終了コードを見て、次に何をするかを決めます。

## やってみよう

### 最初のスクリプト

```bash
mkdir -p ~/scripts
cd ~/scripts
cat > hello.sh <<'EOF'
#!/bin/bash
echo "こんにちは、$(whoami) さん"
EOF
chmod +x hello.sh
./hello.sh
```

```text
こんにちは、learner さん
```

- 1 行目の `#!/bin/bash` を**シバン**と呼びます。「このファイルは bash で動かす」という印です
- `chmod +x` で、動かす権限を足します（[03](03-permissions.md) で学びました）
- `./` は「今いるフォルダの」という意味です。シェルは、決まったフォルダ（`PATH`）の中からしかコマンドを探さないので、`./` を付けて場所を教えます
- `$(whoami)` は、`whoami` の出力（あなたの名前）を、その場に入れます

### 変数

**変数**は、値に名前を付けて、しまっておく入れ物です。

```bash
name="バックアップ"
now=$(date +%Y%m%d-%H%M%S)
echo "${name}を ${now} に作ります"
```

```text
バックアップを 20261129-114226 に作ります
```

- `名前=値` で入れます。`=` の前後に空白を入れてはいけません
- `$名前` で使います。すぐ後ろに文字が続くときは、`${名前}` と囲みます
- `date +%Y%m%d-%H%M%S` は、今の日時を「年月日-時分秒」の形で出します。大きい桁から並ぶので、名前の順に並べると、そのまま古い順になります

パスから名前と親のフォルダを取り出す、`basename` と `dirname` もよく使います。

```bash
path=/home/learner/scripts/hello.sh
basename "$path"
dirname "$path"
```

```text
hello.sh
/home/learner/scripts
```

### 引数を受け取る

スクリプトの名前の後ろに書いた言葉を、**引数**と呼びます。スクリプトの中では、`$1`・`$2` で受け取ります。`$#` は、引数の数です。

```bash
cat > args.sh <<'EOF'
#!/bin/bash
echo "1 つ目: $1"
echo "2 つ目: $2"
echo "引数の数: $#"
EOF
chmod +x args.sh
./args.sh りんご みかん
```

```text
1 つ目: りんご
2 つ目: みかん
引数の数: 2
```

### 終了コードを見る

`$?` は、直前のコマンドの終了コードです。

```bash
ls /tmp > /dev/null
echo $?
```

```text
0
```

<!-- doctest: fails -->
```bash
ls /nothing-here
echo "終了コード: $?"
```

```text
ls: cannot access '/nothing-here': No such file or directory
終了コード: 2
```

スクリプトの終了コードは、`exit <数>` で決めます。`exit` を書かずに最後まで進むと、最後のコマンドの終了コードになります。

> [!TIP]
> `A && B` は「A がうまくいったら B を動かす」、`A || B` は「A がうまくいかなかったら B を動かす」です。どちらも終了コードを見ています。

### if と test で分かれる

```bash
cat > kind.sh <<'EOF'
#!/bin/bash
if [ -d "$1" ]; then
  echo "$1 はフォルダです"
elif [ -f "$1" ]; then
  echo "$1 はファイルです"
else
  echo "$1 は見つかりません" >&2
  exit 1
fi
EOF
chmod +x kind.sh
./kind.sh /tmp
./kind.sh /etc/passwd
```

```text
/tmp はフォルダです
/etc/passwd はファイルです
```

<!-- doctest: fails -->
```bash
./kind.sh /nothing-here
echo "終了コード: $?"
```

```text
/nothing-here は見つかりません
終了コード: 1
```

`[ 条件 ]` は、`test` というコマンドの別の書き方です。`[` の後ろと `]` の前には、空白が要ります。`>&2` は、出力を標準エラー（[02](02-text.md) で学んだ 2 番の出口）に向けます。

| 書き方 | 正しいとき |
|---|---|
| `[ -d パス ]` | フォルダがある |
| `[ -f パス ]` | ファイルがある |
| `[ ! -d パス ]` | フォルダが無い（`!` で逆にする） |
| `[ -z "$a" ]` | 変数の中身が空 |
| `[ "$a" = "$b" ]` | 文字が同じ |
| `[ "$n" -gt 3 ]` | 数が 3 より大きい（`-lt` 小さい、`-eq` 等しい、`-ne` 等しくない） |

### for でくり返す

`for 変数 in 並び; do …; done` は、並びの 1 つずつで、`do` と `done` の間をくり返します。

```bash
for fruit in りんご みかん ぶどう; do
  echo "${fruit}を 1 つ"
done
```

```text
りんごを 1 つ
みかんを 1 つ
ぶどうを 1 つ
```

`*.log` のように書くと、名前が合うファイルの並びになります。`seq 3` は、1 から 3 までの数を 1 行ずつ出すコマンドです。

```bash
mkdir -p ~/scripts/logs
cd ~/scripts/logs
seq 3 > app.log
seq 5 > db.log
for f in *.log; do
  echo "$f: $(wc -l < "$f") 行"
done
```

```text
app.log: 3 行
db.log: 5 行
```

### 関数でまとめる

何度も使う手順は、**関数**として名前を付けます。関数の中の `$1` は、関数に渡した 1 つ目の引数です。

```bash
cd ~/scripts
cat > say.sh <<'EOF'
#!/bin/bash
say() {
  echo "[$(date +%H:%M:%S)] $1"
}
say "始めます"
say "終わりました"
EOF
chmod +x say.sh
./say.sh
```

```text
[11:42:26] 始めます
[11:42:26] 終わりました
```

### tar でまとめる

`tar` は、フォルダを 1 つのファイルにまとめるコマンドです。バックアップによく使います。

```bash
mkdir -p photos
echo "ねこ" > photos/cat.txt
echo "いぬ" > photos/dog.txt
tar -czf photos.tar.gz photos
tar -tzf photos.tar.gz
```

```text
photos/
photos/dog.txt
photos/cat.txt
```

中の順は、ファイルを読んだ順なので、変わることがあります。

| 印 | 意味 |
|---|---|
| `-c` | まとめる（create） |
| `-z` | gzip で小さくする |
| `-f ファイル` | できあがりのファイルの名前 |
| `-t` | 中身の一覧を出す |
| `-x` | 取り出す |
| `-C フォルダ` | そのフォルダに移ってから、まとめる・取り出す |

### 新しいものだけを残す

古いバックアップを消して、新しいものだけを残す手順です。名前の順が古い順になっているファイルを、5 つ作ります。

```bash
mkdir -p ~/scripts/reports
cd ~/scripts/reports
for n in 1 2 3 4 5; do
  touch "report-$n.txt"
done
find . -name 'report-*.txt' | sort
```

```text
./report-1.txt
./report-2.txt
./report-3.txt
./report-4.txt
./report-5.txt
```

`head -n -2` は「お尻の 2 行を除いて、残りを出す」です。消す候補（古いもの）だけが残ります。

```bash
find . -name 'report-*.txt' | sort | head -n -2
```

```text
./report-1.txt
./report-2.txt
./report-3.txt
```

`xargs rm` は、受け取った行を `rm` の引数にして動かします。`-r` は、受け取る行が無いときに `rm` を動かさない印です。

```bash
find . -name 'report-*.txt' | sort | head -n -2 | xargs -r rm
ls
```

```text
report-4.txt  report-5.txt
```

> [!TIP]
> 書いたスクリプトは、`shellcheck <ファイル>` で見てもらえます。まちがえやすい書き方を見つけて、直し方を教えてくれます。

### 決まった時刻に動かす（cron）

**cron**（クーロン）は、決まった時刻にコマンドを動かす係のプログラムです。いつ何を動かすかを、**crontab** という表に 1 行ずつ書きます。

```text
30 3 * * * /home/learner/scripts/backup.sh /home/learner/notes /home/learner/backups >> /home/learner/backup.log 2>&1
```

前の 5 つの欄が「いつ」、残りが「何を」です。この行は、毎日 3 時 30 分にバックアップを動かし、出力とエラーをログに書き足します。

> [!NOTE]
> cron は、コンピューター全体の時刻の設定（`/etc/localtime`）で動きます。練習用の Linux は日本の時刻にしてありますが、本物のサーバーは UTC（日本より 9 時間おそい時刻）のことがよくあります。crontab に書く前に、`date` で時刻を確かめましょう。

| 欄 | 意味 | 書ける値 |
|---|---|---|
| 1 | 分 | 0〜59 |
| 2 | 時 | 0〜23 |
| 3 | 日 | 1〜31 |
| 4 | 月 | 1〜12 |
| 5 | 曜日 | 0〜7（0 と 7 が日曜） |

`*` は「どれでも」、`*/10` は「10 ごと」です。たとえば `*/10 * * * *` は 10 分ごと、`0 9 * * 1` は毎週月曜の 9 時です。

本当に動かしてみます。練習用の Linux では、cron は止まっているので、まず起こします。次の行は「毎分、cron.log に 1 行書き足す」です。

```bash
sudo service cron start
echo '* * * * * echo "cron が動かしました" >> /home/learner/cron.log' | crontab -
crontab -l
```

```text
 * Starting periodic command scheduler cron
   ...done.
* * * * * echo "cron が動かしました" >> /home/learner/cron.log
```

`crontab -` は、標準入力から表を読んで登録します。1〜2 分待ってから、ログを見ます。

<!-- doctest: skip -->
```bash
cat ~/cron.log
```

```text
cron が動かしました
cron が動かしました
```

見終わったら、`crontab -r` で表を消します。消さないと、ずっと書き足し続けます。

```bash
crontab -r
```

## ミッション：バックアップ係を作れ

大事なフォルダを、毎日まとめて残す係を作ります。`~/missions/linux-05/backup.sh` を書いて、次のとおりに動くようにしましょう。

```text
./backup.sh <まとめるフォルダ> <置き場>
```

1. まとめるフォルダが無ければ、説明を出して、終了コード 1 で終わる（置き場には何も作らない）
2. 置き場（無ければ作る）に、`<フォルダの名前>-<日時>.tar.gz` を作る（日時は `date +%Y%m%d-%H%M%S` の形）
3. 置き場には、そのフォルダのまとめを、新しいものから 3 つだけ残す

```bash
lab start linux-05
```

作業場所には、まとめる練習用の `data` フォルダと、決まりだけを書いた `backup.sh` があります。`backup.sh` に書き足して、`./backup.sh data backups` のように試しましょう。採点では、`backup.sh` を何度か動かして確かめます。

<!-- doctest: fails -->
```bash
lab check linux-05
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint linux-05` で、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

書いたら `chmod +x backup.sh` で動かせるようにし、`./backup.sh data backups` のように試しましょう。この回の「tar でまとめる」と「新しいものだけを残す」を組み合わせます。

</details>

<details markdown="1">
<summary>答えの例</summary>

`cat > backup.sh <<'EOF'` で、ひな形を書きかえます。

```bash
cd ~/missions/linux-05
cat > backup.sh <<'EOF'
#!/bin/bash
# バックアップ係。使い方: ./backup.sh <まとめるフォルダ> <置き場>
if [ $# -ne 2 ]; then
  echo "使い方: ./backup.sh <まとめるフォルダ> <置き場>" >&2
  exit 1
fi
src="$1"
dest="$2"
if [ ! -d "$src" ]; then
  echo "まとめるフォルダ $src が見つかりません" >&2
  exit 1
fi

mkdir -p "$dest"
name=$(basename "$src")
now=$(date +%Y%m%d-%H%M%S)
tar -czf "$dest/$name-$now.tar.gz" -C "$(dirname "$src")" "$name"
echo "$dest/$name-$now.tar.gz を作りました"

find "$dest" -name "$name-*.tar.gz" | sort | head -n -3 | xargs -r rm
EOF
chmod +x backup.sh
```

試してから、採点します。

```bash
./backup.sh data backups
ls backups
lab check linux-05
```

`-C "$(dirname "$src")" "$name"` は「親のフォルダに移ってから、フォルダの名前でまとめる」です。こうすると、tar.gz の中が `data/…` の形になります。

最後の行は、名前が `<フォルダの名前>-` で始まるまとめだけを数えます。置き場をほかのフォルダと分け合っても、ほかのフォルダのまとめを消しません。

</details>

## まとめ

| 書き方 | すること |
|---|---|
| `#!/bin/bash` | シバン。bash で動かす印 |
| `chmod +x` と `./名前` | 動かせるようにして、動かす |
| `名前=値` `$名前` `${名前}` | 変数に入れる・使う |
| `$(コマンド)` | コマンドの出力を、その場に入れる |
| `$1` `$2` `$#` | 引数・引数の数 |
| `$?` `exit 1` | 直前の終了コード・終了コードを決めて終わる |
| `if [ -d パス ]; then … fi` | 条件で分かれる |
| `for f in *.log; do … done` | くり返す |
| `名前() { … }` | 関数を作る |
| `tar -czf` `tar -tzf` | まとめる・中身を見る |
| `crontab -` `crontab -l` `crontab -r` | cron の表を登録する・見る・消す |

[ボス戦へ →](boss.md)
