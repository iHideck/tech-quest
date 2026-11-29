# 01 シェルとファイルの地図

文字を打って Linux を動かす、最初の一歩です。この回で、次のことができるようになります。

- 今いる場所を知り、フォルダの間を歩き回る
- ファイルを作り、写し、動かし、消す
- 迷子のファイルを、名前で探し出す

## しくみ

### シェルは「通訳」

キーボードで打った文字は、次の順に伝わります。

![図: あなたがキーを打つと、ターミナル、シェル（bash）、カーネル、ハードウェアの順に命令が伝わり、結果が画面に返ってくる](images/shell-layers.svg)

- **ターミナル**は、文字を打つための窓です
- **シェル**は、打った文字を読んで、プログラムを動かす通訳です。この教材のシェルは `bash` です
- **カーネル**は、CPU やディスクを動かす Linux の中心です

ターミナルに出ている `learner@lab:~$` を、**プロンプト**と呼びます。「`learner` さんが、`lab` というコンピューターの `~` にいて、入力を待っています」という意味です。

### ファイルは 1 本の木

Linux のファイルは、すべて `/`（ルート）から枝分かれする 1 本の木にぶら下がっています。

![図: / の下に bin・etc・home・tmp・var・workspace が並び、home の下にあなたのホーム learner、var の下に log がある](images/filesystem-tree.svg)

木の中の場所の書き方を、**パス**と呼びます。書き方は 2 通りあります。

| 書き方 | 例 | 意味 |
|---|---|---|
| 絶対パス | `/home/learner/practice` | `/` から順にたどる。どこにいても同じ場所を指す |
| 相対パス | `practice/notes` | 今いる場所からたどる |

よく使う記号も覚えておきましょう。`~` はあなたのホーム（`/home/learner`）、`.` は今いる場所、`..` は 1 つ上のフォルダです。

## やってみよう

練習用の Linux に入って、上から順に打ってみましょう。コマンドの下の枠は、出てくる結果の例です。

### 今いる場所を知る

```bash
pwd
whoami
```

```text
/home/learner
learner
```

`pwd` は今いる場所、`whoami` は自分のユーザー名を出します。

### 中身を見る

```bash
ls /
```

```text
bin                etc   lib.usr-is-merged  proc  sbin.usr-is-merged  usr
bin.usr-is-merged  home  media              root  srv                 var
boot               labs  mnt                run   sys                 workspace
dev                lib   opt                sbin  tmp
```

`ls` は、フォルダの中身を並べます。図の木と同じ名前が見つかりますね。`-l` を付けると、大きさや持ち主などの詳しいことも出ます。

```bash
ls -l /workspace
```

### 歩き回る

`cd` で場所を移ります。行き先を書かないと、ホームに帰ります。

```bash
cd /var/log
pwd
cd ..
pwd
cd
pwd
```

```text
/var/log
/var
/home/learner
```

### 作る・写す・動かす・消す

```bash
mkdir -p ~/practice/notes
cd ~/practice
echo "はじめてのメモ" > notes/memo.txt
cat notes/memo.txt
```

```text
はじめてのメモ
```

`mkdir` はフォルダを作ります。`-p` を付けると、途中のフォルダもまとめて作ります。`echo "…" > ファイル` は、文字をファイルに書き込みます。`cat` はファイルの中身を出します。

```bash
cp notes/memo.txt notes/copy.txt
mv notes/copy.txt notes/renamed.txt
ls notes
```

```text
memo.txt  renamed.txt
```

`cp` は写し（コピー）を作り、`mv` は動かします。同じフォルダの中で動かすと、名前を変えたことになります。

```bash
rm notes/renamed.txt
tree ~/practice
```

```text
/home/learner/practice
└── notes
    └── memo.txt

2 directories, 1 file
```

> [!WARNING]
> `rm` で消したファイルは、ごみ箱に入らず、すぐに消えます。本物のサーバーでは、消す前に `ls` で中身を確かめる癖を付けましょう。

### 隠れたファイルを見る

名前が `.` で始まるファイルやフォルダは、ふだんの `ls` では見えません。`-a` を付けると見えます。

```bash
ls -a ~
```

```text
.  ..  .bash_logout  .bashrc  .cache  .profile  practice
```

`.bashrc` は、シェルの設定ファイルです。設定ファイルは、このように隠れていることがよくあります。

### 名前で探す

`find <どこから> -name <名前>` で、フォルダの奥まで探せます。`*` は「何文字でもよい」という意味です。

```bash
find ~/practice -name "*.txt"
```

```text
/home/learner/practice/notes/memo.txt
```

### 困ったら man

コマンドの説明書は `man <コマンド>` で読めます。`q` で閉じます。

<!-- doctest: skip -->
```bash
man ls
```

> [!TIP]
> 打つ手間を減らす技が 2 つあります。名前の途中で `Tab` キーを押すと、残りを補ってくれます。`↑` キーを押すと、前に打ったコマンドが出てきます。

## ミッション：迷子の宝を探せ

迷路のフォルダのどこかに、宝のファイル `treasure.txt` が隠れています。見つけ出して、`goal` フォルダに動かしましょう。

```bash
lab start linux-01
```

準備ができたら、`~/missions/linux-01` に入って探します。できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check linux-01
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint linux-01` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

宝は、名前が `.` で始まる隠れたフォルダの中にあります。`ls -a` で見つけましょう。

</details>

<details markdown="1">
<summary>答えの例</summary>

`find` で場所を調べてから、`mv` で動かします。

```bash
cd ~/missions/linux-01
find maze -name treasure.txt
mv maze/.hidden/old-box/inner/treasure.txt goal/
lab check linux-01
```

</details>

## まとめ

| コマンド | すること |
|---|---|
| `pwd` | 今いる場所を出す |
| `ls`（`-l` `-a`） | 中身を並べる（詳しく・隠れたものも） |
| `cd` | 場所を移る。何も書かないとホームへ |
| `mkdir -p` | フォルダを作る |
| `cp` `mv` `rm` | 写す・動かす（名前を変える）・消す |
| `cat` | ファイルの中身を出す |
| `find` | 名前で探す |
| `man` | 説明書を読む |

[つぎのレッスンへ →](02-text.md)
