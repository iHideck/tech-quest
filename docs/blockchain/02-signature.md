# 02 公開鍵暗号と電子署名

ハッシュを使うと「書きかえられたか」は分かります。でも「だれが書いたか」は分かりません。ファイルとハッシュの一覧を、まとめてすりかえられたら終わりです。**電子署名**を使うと、だれが書いたかを確かめられます。この回で、次のことができるようになります。

- 秘密鍵と公開鍵のペアを作る
- 文書に署名し、公開鍵で確かめる
- 公開鍵から、ブロックチェーンのアドレスを作る

## しくみ

### 鍵のペア

**公開鍵暗号**は、2 つで 1 組の鍵を使うしくみです。

- **秘密鍵**は、自分だけが持つ鍵です。中身は、32 バイト（256 ビット）のでたらめな数です
- **公開鍵**は、秘密鍵から計算で作る鍵です。みんなに配ってかまいません

![図: 秘密鍵から公開鍵を計算し、公開鍵を Keccak-256 でハッシュにした最後の 20 バイトがアドレスになる。逆向きには戻せない。秘密鍵は自分だけが持ち、公開鍵とアドレスはみんなに配ってよい](images/key-pair.svg)

秘密鍵から公開鍵は計算できますが、公開鍵から秘密鍵は計算できません。この計算には、**楕円曲線**という数学を使います。ビットコインとイーサリアムは、**secp256k1** という名前の曲線を使っています。

ブロックチェーンでは、公開鍵をハッシュにして短くした**アドレス**を、送り先の名前として使います。

### 署名と検証

**電子署名**は、文書のハッシュと秘密鍵から作る、短いデータです。受け取った人は、送った人の公開鍵を使って、署名が文書と合うかを確かめます。これを**検証**と呼びます。

```mermaid
sequenceDiagram
  participant A as alice（秘密鍵を持つ）
  participant B as bob（alice の公開鍵を持つ）
  A->>A: 注文書のハッシュを作り、秘密鍵で署名する
  A->>B: 注文書と署名を送る
  B->>B: 注文書のハッシュを作り、公開鍵で署名と照らし合わせる
  Note over B: 合えば「alice が書いた」「書きかえられていない」の 2 つが分かる
```

検証で合えば、次の 2 つが分かります。

- その公開鍵と組になる秘密鍵を持つ人が、署名した（なりすましではない）
- 署名のあとで、文書が 1 文字も書きかえられていない

ブロックチェーンの取引にも、送る人の署名が付いています。だから、他人のお金を勝手に動かせません。

> [!WARNING]
> 秘密鍵を持っている人は、その鍵のお金を自由に動かせます。秘密鍵と、秘密鍵のもとになる**シードフレーズ**（英単語を 12〜24 個並べたもの）は、だれにも教えてはいけません。「サポート係です」「設定を直します」などと言って聞き出そうとする人は、詐欺です。

## やってみよう

### 鍵を作る

`openssl` は、暗号の計算をまとめた道具です。secp256k1 の秘密鍵を作ります。

```bash
mkdir -p ~/sign-lab
cd ~/sign-lab
openssl ecparam -name secp256k1 -genkey -noout -out alice.key
cat alice.key
```

```text
-----BEGIN EC PRIVATE KEY-----
MHQCAQEEIE2DYmvnz0Dst+EOgsHd/lorD19Ies3DFMwvdgS2n9iMoAcGBSuBBAAK
oUQDQgAEQSsX7mVlltzExqTZnHa6xJYsIx4SrW8dEm6cLb8FR/xWNqVneK1c5SQG
YtR7ZbsP3jQogNupocQimiaoZJkHKg==
-----END EC PRIVATE KEY-----
```

`ecparam -name secp256k1 -genkey` は「secp256k1 の曲線で、鍵を作る」という意味です。中身はでたらめな数なので、毎回ちがいます。この形（**PEM**）は、バイトの並びを文字に直して、前後に印を付けたものです。

秘密鍵から、公開鍵を取り出します。

```bash
openssl ec -in alice.key -pubout -out alice.pub
cat alice.pub
```

```text
read EC key
writing EC key
-----BEGIN PUBLIC KEY-----
MFYwEAYHKoZIzj0CAQYFK4EEAAoDQgAEQSsX7mVlltzExqTZnHa6xJYsIx4SrW8d
Em6cLb8FR/xWNqVneK1c5SQGYtR7ZbsP3jQogNupocQimiaoZJkHKg==
-----END PUBLIC KEY-----
```

`read EC key` と `writing EC key` は、`openssl` が「読んで、書いた」と知らせる文です。

### 鍵の中身を見る

`-text` を付けると、鍵の中身を 16 進数で見られます。

```bash
openssl ec -in alice.key -text -noout
```

```text
read EC key
Private-Key: (256 bit)
priv:
    4d:83:62:6b:e7:cf:40:ec:b7:e1:0e:82:c1:dd:fe:
    5a:2b:0f:5f:48:7a:cd:c3:14:cc:2f:76:04:b6:9f:
    d8:8c
pub:
    04:41:2b:17:ee:65:65:96:dc:c4:c6:a4:d9:9c:76:
    ba:c4:96:2c:23:1e:12:ad:6f:1d:12:6e:9c:2d:bf:
    05:47:fc:56:36:a5:67:78:ad:5c:e5:24:06:62:d4:
    7b:65:bb:0f:de:34:28:80:db:a9:a1:c4:22:9a:26:
    a8:64:99:07:2a
ASN1 OID: secp256k1
```

`priv` が秘密鍵で、32 バイトあります。`pub` が公開鍵で、最初の `04` のあとに、曲線の上の点の X（32 バイト）と Y（32 バイト）が続きます。

### 署名する

注文書を作り、alice の秘密鍵で署名します。

```bash
echo "ノートを 3 冊ください" > order.txt
openssl dgst -sha256 -sign alice.key -out order.sig order.txt
wc -c order.sig
```

```text
71 order.sig
```

`dgst -sha256` は「SHA-256 でハッシュを作る」、`-sign alice.key` は「そのハッシュに、秘密鍵で署名する」という意味です。署名は 70 バイトほどで、作るたびに少しずつちがいます。

### 確かめる

bob の立場になって、alice の公開鍵で確かめます。

```bash
openssl dgst -sha256 -verify alice.pub -signature order.sig order.txt
```

```text
Verified OK
```

`Verified OK` は「署名が合った」という意味です。

### 書きかえると

注文書の「3」を「30」に書きかえてから、もう一度確かめます。

```bash
echo "ノートを 30 冊ください" > order.txt
```

<!-- doctest: fails -->
```bash
openssl dgst -sha256 -verify alice.pub -signature order.sig order.txt
```

```text
Verification failure
```

文書が変わるとハッシュが変わるので、署名と合わなくなります。元に戻しておきます。

```bash
echo "ノートを 3 冊ください" > order.txt
```

### なりすましを見破る

mallory が自分の鍵を作り、alice のふりをして署名したとします。

```bash
openssl ecparam -name secp256k1 -genkey -noout -out mallory.key
openssl ec -in mallory.key -pubout -out mallory.pub
openssl dgst -sha256 -sign mallory.key -out fake.sig order.txt
```

alice の公開鍵で確かめると、合いません。

<!-- doctest: fails -->
```bash
openssl dgst -sha256 -verify alice.pub -signature fake.sig order.txt
```

```text
Verification failure
```

mallory は、alice の秘密鍵を持っていません。そのため、alice の公開鍵で合う署名は作れません。

ところが、mallory の公開鍵で確かめると、合ってしまいます。

```bash
openssl dgst -sha256 -verify mallory.pub -signature fake.sig order.txt
```

```text
Verified OK
```

`Verified OK` が出ても、それは「この公開鍵の持ち主が署名した」という意味でしかありません。**だれの公開鍵で確かめたか**が大切です。

### 公開鍵からアドレスを作る

イーサリアムのアドレスは、公開鍵の X と Y（64 バイト）を **Keccak-256**（ケチャック。SHA-3 のもとになったハッシュ関数）でハッシュにして、最後の 20 バイトを取ったものです。順に作ってみましょう。

まず、公開鍵の X と Y を取り出します。

```bash
openssl ec -pubin -in alice.pub -outform DER 2>/dev/null | tail -c 64 | xxd -p -c 64
```

```text
412b17ee656596dcc4c6a4d99c76bac4962c231e12ad6f1d126e9c2dbf0547fc5636a56778ad5ce5240662d47b65bb0fde342880dba9a1c4229a26a86499072a
```

`-outform DER` は、公開鍵をバイトの並び（**DER**）で出す指定です。その最後の 64 バイトが、X と Y です。`tail -c 64` で最後の 64 バイトを取り、`xxd -p` で 16 進数の文字にしています。`2>/dev/null` は、`read EC key` などの知らせを捨てる書き方です。

次に、Keccak-256 でハッシュにします。`cast` は、イーサリアムの道具の Foundry に入っているコマンドです。`0x` は「ここから 16 進数」という印です。

```bash
pub=$(openssl ec -pubin -in alice.pub -outform DER 2>/dev/null | tail -c 64 | xxd -p -c 64)
cast keccak "0x$pub"
```

```text
0x9aff095959d3c292be2f8d959a71e6dbcb7dd6186357548fdbd684310436e045
```

最後の 20 バイト（40 文字）を取ると、アドレスです。`cut -c 27-` は、27 文字目から最後までを取り出します。

```bash
echo "0x$(cast keccak "0x$pub" | cut -c 27-)"
```

```text
0x9a71e6dbcb7dd6186357548fdbd684310436e045
```

何度も使うので、この手順に `address` という名前を付けます。このような名前付きの手順を、シェルの**関数**と呼びます。`$1` には、関数に渡した 1 つ目の値（公開鍵のファイル）が入ります。

```bash
address() {
  local pub
  pub=$(openssl ec -pubin -in "$1" -outform DER 2>/dev/null | tail -c 64 | xxd -p -c 64)
  echo "0x$(cast keccak "0x$pub" | cut -c 27-)"
}
address alice.pub
address mallory.pub
```

```text
0x9a71e6dbcb7dd6186357548fdbd684310436e045
0xff552ec78deadbfec2c3f703deee2307b5f18153
```

公開鍵がちがえば、アドレスもちがいます。アドレスが分かっていれば、届いた公開鍵が本人のものかを確かめられます。

> [!NOTE]
> ウォレットは、アドレスを `0x9a71E6DbcB7dD6…` のように、大文字と小文字を混ぜて表示することがあります。これは打ちまちがいを見つけるための印で、アドレスとしては同じものです。

## ミッション：本物の注文書を見抜け

あなたは文房具の問屋です。取引先のお店から、署名付きの注文書が 8 通届きました。ところが、途中で書きかえられたものや、お店のふりをした偽物が混ざっています。

お店のアドレスは `shop.txt` に書いてあります。`keys/` には公開鍵が 3 つありますが、どれがお店のものかは分かりません。お店の鍵を見つけて、本物の注文書の名前を `~/missions/blockchain-02/answer.txt` に、1 行に 1 つずつ書きましょう。

```bash
lab start blockchain-02
```

書けたら、採点します。

<!-- doctest: fails -->
```bash
lab check blockchain-02
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint blockchain-02` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`cd ~/missions/blockchain-02` で作業場所に入り、`cat shop.txt` でお店のアドレスを見ましょう。`keys/` の 3 つの公開鍵のうち、アドレスが同じになるものが、お店の鍵です。

</details>

<details markdown="1">
<summary>答えの例</summary>

まず、3 つの公開鍵のアドレスを作り、`shop.txt` と比べます。ターミナルを開き直したときは、やってみようの `address` 関数を、もう一度打ってから進めます。

```bash
cd ~/missions/blockchain-02
cat shop.txt
for key in keys/*.pem; do
  echo "$key $(address "$key")"
done
```

```text
お店のアドレス: 0x5fb47649186036b9d9ab91ec44a78f8ee5554b38
keys/key-a.pem 0x5fb47649186036b9d9ab91ec44a78f8ee5554b38
keys/key-b.pem 0x381acfb18459ccd78b75c6337fa91c64fc665858
keys/key-c.pem 0x8279a174b96f58a4dc03ff87dc20f3a42f1ded64
```

この例では、`key-a.pem` がお店の鍵です。どの鍵になるかは毎回変わるので、比べる部分を `if` に任せます。

```bash
shop=$(grep -o '0x[0-9a-f]*' shop.txt)
for key in keys/*.pem; do
  if [ "$(address "$key")" = "$shop" ]; then shop_key=$key; fi
done
echo "お店の鍵は $shop_key です"
```

```text
お店の鍵は keys/key-a.pem です
```

お店の鍵で、注文書を 1 通ずつ確かめます。合ったものの名前だけを `answer.txt` に書きます。`${order%.txt}.sig` は、名前の最後の `.txt` を `.sig` に取りかえる書き方です。`> /dev/null` で `Verified OK` などの文を捨て、合ったかどうかだけを `if` で見ています。

```bash
for order in orders/*.txt; do
  if openssl dgst -sha256 -verify "$shop_key" -signature "${order%.txt}.sig" "$order" > /dev/null; then
    basename "$order"
  fi
done > answer.txt
cat answer.txt
lab check blockchain-02
```

```text
order-4.txt
order-6.txt
🔍 blockchain-02「本物の注文書を見抜け」を確かめています…
✅ 本物の注文書 2 通を、すべて見抜きました
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| `openssl ecparam -name secp256k1 -genkey -noout -out 鍵` | secp256k1 の秘密鍵を作る |
| `openssl ec -in 鍵 -pubout -out 公開鍵` | 秘密鍵から公開鍵を取り出す |
| `openssl dgst -sha256 -sign 秘密鍵 -out 署名 文書` | 文書に署名する |
| `openssl dgst -sha256 -verify 公開鍵 -signature 署名 文書` | 署名を検証する |
| `cast keccak` | Keccak-256 のハッシュを作る |
| 秘密鍵・公開鍵 | 自分だけが持つ鍵と、そこから計算して配る鍵 |
| 電子署名 | 文書のハッシュと秘密鍵から作るデータ。公開鍵で検証できる |
| アドレス | 公開鍵をハッシュにして短くした、送り先の名前 |
| シードフレーズ | 秘密鍵のもとになる単語の並び。だれにも教えない |

[つぎのレッスンへ →](03-chain.md)
