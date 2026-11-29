# 03 ユーザーと権限

Linux は、何人もの人やプログラムが、1 台を分け合って使います。だれが、どのファイルに、何をしてよいか。それを決めるのが権限です。この回で、次のことができるようになります。

- 自分がだれで、どのグループにいるかを調べる
- `ls -l` の `rwx` を読んで、だれが何をできるかを知る
- `chmod`・`chown`・`sudo` で、権限を直す

## しくみ

### ユーザーとグループ

- **ユーザー**は、Linux を使う人やプログラムの名札です。1 人ずつ、**UID** という番号を持ちます
- **グループ**は、ユーザーの集まりです。同じグループの人に、まとめて権限を渡せます
- **root**（ルート）は、UID が 0 の特別なユーザーです。どのファイルにも、何でもできます

### rwx の読み方

ファイルには、持ち主とグループが 1 つずつ決まっています。そのうえで「持ち主」「グループの人」「ほかの人」の 3 組に、何をしてよいかを `r`・`w`・`x` で決めます。

![図: ls -l の頭の 10 文字のうち、1 文字目は種類、続く 3 文字ずつが持ち主・グループ・ほかの人の権限。r は 4、w は 2、x は 1 で、足すと 1 けたの数になる。rwxr-x--- は 750](images/permissions.svg)

`r`・`w`・`x` の意味は、ファイルとフォルダで少しちがいます。

| 文字 | ファイルなら | フォルダなら |
|---|---|---|
| `r`（read） | 中身を読める | 中の名前を見られる（`ls`） |
| `w`（write） | 中身を書きかえられる | 中にファイルを作れる・消せる |
| `x`（execute） | プログラムとして動かせる | 中に入れる（`cd`）・中のファイルに手が届く |

## やってみよう

### 自分を知る

```bash
whoami
id
```

```text
learner
uid=1000(learner) gid=1000(learner) groups=1000(learner),105(wireshark)
```

`id` は、自分の UID と、入っているグループを出します。`gid` は、自分が作ったファイルに付くグループです。`wireshark` は、ネットワークを流れるデータを読み取る道具を使うためのグループです。

### ユーザーとグループの名簿

ユーザーの名簿は `/etc/passwd`、グループの名簿は `/etc/group` にあります。

```bash
grep learner /etc/passwd
head -3 /etc/passwd
```

```text
learner:x:1000:1000::/home/learner:/bin/bash
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
```

1 行が 1 人のユーザーで、`:` で区切られた欄に、次のことが書いてあります。

| 欄 | 例 | 意味 |
|---|---|---|
| 1 | `learner` | ユーザーの名前 |
| 2 | `x` | パスワードは別のファイル（`/etc/shadow`）にある、という印 |
| 3・4 | `1000` | UID と、主なグループの番号（GID） |
| 6 | `/home/learner` | ホーム |
| 7 | `/bin/bash` | ログインしたときに動くシェル。`nologin` は、人がログインしないプログラム用のユーザー |

```bash
grep wireshark /etc/group
```

```text
wireshark:x:105:learner
```

グループ `wireshark` の仲間に、`learner` が入っています。

### ls -l で権限を読む

```bash
mkdir -p ~/perm
cd ~/perm
echo "ひみつのメモ" > memo.txt
ls -l memo.txt
```

```text
-rw-r--r-- 1 learner learner 19 Nov 29 11:31 memo.txt
```

`-rw-r--r--` は「ファイルで、持ち主は読み書きでき、グループの人とほかの人は読むだけ」です。その後ろの `learner learner` が、持ち主とグループです。

### 断られてみる

`/etc/shadow` を読んでみます。

<!-- doctest: fails -->
```bash
cat /etc/shadow
```

```text
cat: /etc/shadow: Permission denied
```

`Permission denied` は「権限がありません」という意味です。わけを `ls -l` で調べます。

```bash
ls -l /etc/shadow
```

```text
-rw-r----- 1 root shadow 623 Nov 29 10:42 /etc/shadow
```

持ち主は `root`、グループは `shadow` です。ほかの人（あなた）の権限は `---` なので、読めません。`/etc/shadow` には、パスワードを確かめるための値がしまってあります。

### sudo で root の力を借りる

`sudo <コマンド>` は、そのコマンドだけを root として動かします。

```bash
sudo id
sudo head -1 /etc/shadow
```

```text
uid=0(root) gid=0(root) groups=0(root)
root:*:20767:0:99999:7:::
```

今度は読めました。この練習用の Linux では、パスワードを聞かれずに `sudo` を使えます。ふつうのサーバーでは、自分のパスワードを聞かれます。

> [!WARNING]
> root は、大事なファイルも消せてしまいます。本物のサーバーで `sudo` を付けるときは、打つ前にもう一度コマンドを読みましょう。

### chmod で権限を変える（数字）

`chmod <数字> <ファイル>` で、権限をまとめて決めます。3 けたの数字は、左から順に、持ち主・グループ・ほかの人の権限です。1 けたは、`r` を 4、`w` を 2、`x` を 1 として足した数です。

```bash
chmod 600 memo.txt
ls -l memo.txt
```

```text
-rw------- 1 learner learner 19 Nov 29 11:31 memo.txt
```

持ち主の `6`（4+2）は、読み書きできるという意味です。グループとほかの人の `0` は、何もできないという意味です。よく使う数字を覚えておくと便利です。

| 数字 | 文字 | 向いているもの |
|---|---|---|
| `600` | `rw-------` | 自分だけが読み書きするファイル（日記・鍵） |
| `644` | `rw-r--r--` | だれでも読めて、書くのは自分だけのファイル |
| `700` | `rwx------` | 自分だけが使うフォルダ |
| `755` | `rwxr-xr-x` | だれでも使えて、変えるのは自分だけのフォルダやプログラム |

### chmod で権限を変える（記号）

足したり引いたりするときは、記号が便利です。シェルスクリプト（コマンドを並べたファイル）を作って、動かしてみます。

ファイルは、`cat > ファイル <<'EOF'` で作ります。これを**ヒアドキュメント**と呼びます。次の行から、`EOF` だけの行までが、ファイルの中身になります。1 行ずつ打つと、行の頭に `>` が出ます。そのまま続けて打ち、最後に `EOF` と打って `Enter` を押します。途中でやめたいときは `Ctrl+C` を押します。

```bash
cat > hello.sh <<'EOF'
#!/bin/bash
echo "こんにちは"
EOF
ls -l hello.sh
```

```text
-rw-r--r-- 1 learner learner 35 Nov 29 11:31 hello.sh
```

`x` が無いので、まだ動かせません。

<!-- doctest: fails -->
```bash
./hello.sh
```

```text
bash: ./hello.sh: Permission denied
```

`u+x` で、持ち主（`u`）に `x` を足します。

```bash
chmod u+x hello.sh
ls -l hello.sh
./hello.sh
```

```text
-rwxr--r-- 1 learner learner 35 Nov 29 11:31 hello.sh
こんにちは
```

記号は「だれに」「足すか引くか」「何を」の 3 つを並べます。

| だれに | 足すか引くか | 何を |
|---|---|---|
| `u` 持ち主、`g` グループ、`o` ほかの人、`a` 全員 | `+` 足す、`-` 引く、`=` ちょうどにする | `r`・`w`・`x` |

たとえば `chmod go-r memo.txt` は「グループとほかの人から、読む権限を引く」です。

### フォルダの x

フォルダから `x` を引くと、中のファイルに手が届かなくなります。

```bash
mkdir box
echo "箱の中身" > box/item.txt
chmod 600 box
```

<!-- doctest: fails -->
```bash
cat box/item.txt
```

```text
cat: box/item.txt: Permission denied
```

```bash
chmod 700 box
cat box/item.txt
```

```text
箱の中身
```

ファイルの権限が正しくても、通り道のフォルダに `x` が無ければ読めません。

### chown で持ち主とグループを変える

グループで使う共有のフォルダを作ります。まず、グループ `team` と、その仲間のユーザー `hana` を作ります。

```bash
sudo groupadd team
sudo useradd -m -G team hana
id hana
```

```text
uid=1001(hana) gid=1002(hana) groups=1002(hana),1001(team)
```

`chown <持ち主>:<グループ> <ファイル>` で、持ち主とグループを変えます。持ち主を変えられるのは root だけです。グループは、持ち主が自分の入っているグループにだけ変えられます。learner は `team` に入っていないので、ここでは `sudo` を付けます。

```bash
mkdir share
sudo chown learner:team share
chmod 770 share
ls -ld share
```

```text
drwxrwx--- 2 learner team 4096 Nov 29 11:31 share
```

`ls -ld` は、フォルダの中身ではなく、フォルダそのものを出します。`team` の仲間は、`share` を読み書きでき、ほかの人は入れません。

> [!NOTE]
> 自分をグループに足したとき（`sudo usermod -aG team learner`）は、ログインし直したシェルから効きます。今のシェルは、始まったときのグループのままです。

### 新しいファイルの権限（umask）

`umask` は、新しく作るファイルから「落としておく権限」です。`touch <ファイル>` は、空のファイルを作るコマンドです。

```bash
umask
touch new.txt
mkdir newdir
ls -ld new.txt newdir
```

```text
0022
-rw-r--r-- 1 learner learner    0 Nov 29 11:31 new.txt
drwxr-xr-x 2 learner learner 4096 Nov 29 11:31 newdir
```

新しいファイルは `666`（`rw-rw-rw-`）、新しいフォルダは `777`（`rwxrwxrwx`）から、umask に入っている権限を落とした形で作られます。`022` は「グループとほかの人の `w`」なので、`644` と `755` になります。

```bash
(umask 077; touch private.txt)
ls -l private.txt
```

```text
-rw------- 1 learner learner 0 Nov 29 11:31 private.txt
```

`077` は「グループとほかの人の `rwx` 全部」なので、`rw-------`（`600`）になります。`( )` の中で変えた umask は、`( )` の中だけで効きます。

## ミッション：秘密の日記を守れ

あなたの部屋の権限が、めちゃくちゃになっています。日記はだれでも読めて、手紙は root に取られています。`~/missions/linux-03` にある 4 つを、次のとおりに直しましょう。

| もの | 直したあとの姿 |
|---|---|
| `diary.txt` | 自分だけが読み書きできる。ほかはだれも読めない |
| `club/` | グループを `club` にする。自分と `club` の仲間は、中を見てファイルを作れる。ほかの人は、中を見ることも入ることもできない |
| `lock.sh` | だれでも読んで動かせる。書きかえられるのは自分だけ |
| `letter.txt` | 持ち主を自分（`learner`）にする。自分だけが読み書きできる |

同じことが、作業場所の `orders.txt` にも書いてあります。

```bash
lab start linux-03
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check linux-03
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint linux-03` で、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

まず `ls -l` で今の権限を見ます。「自分だけが読み書き」を `rw-------` のような文字にしてから、数字に直しましょう。

</details>

<details markdown="1">
<summary>答えの例</summary>

言葉を文字に、文字を数字に直してから、`chmod` します。持ち主を変えるところと、自分の入っていないグループ（`club`）に変えるところは、`sudo` が要ります。

| もの | 文字 | 数字 |
|---|---|---|
| `diary.txt` | `rw-------` | `600` |
| `club/` | `rwxrwx---` | `770` |
| `lock.sh` | `rwxr-xr-x` | `755` |
| `letter.txt` | `rw-------` | `600` |

```bash
cd ~/missions/linux-03
chmod 600 diary.txt
sudo chgrp club club
chmod 770 club
chmod 755 lock.sh
sudo chown learner:learner letter.txt
chmod 600 letter.txt
ls -l
lab check linux-03
```

`chgrp <グループ> <ファイル>` は、グループだけを変えるコマンドです。`sudo chown learner:club club` と打っても同じです。

</details>

## まとめ

| コマンド | すること |
|---|---|
| `whoami` `id` | 自分の名前・UID・グループを出す |
| `/etc/passwd` `/etc/group` | ユーザーとグループの名簿 |
| `ls -l` `ls -ld` | 権限・持ち主・グループを見る（フォルダそのものを見る） |
| `chmod 640` `chmod u+x` | 権限を変える（数字で・記号で） |
| `chown 持ち主:グループ` `chgrp` | 持ち主とグループを変える |
| `sudo` | そのコマンドだけ root として動かす |
| `groupadd` `useradd` | グループ・ユーザーを作る |
| `umask` | 新しいファイルから落としておく権限 |

[つぎのレッスンへ →](04-processes.md)
