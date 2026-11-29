# 05 取引とスマートコントラクト

ブロックに入るデータは、おもに**取引**（トランザクション）です。この回では、自分のコンピューターの中だけで動く練習用のイーサリアムを起こして、送金とスマートコントラクトを試します。この回で、次のことができるようになります。

- 取引・ウォレット・二重支払いのしくみを説明できる
- `anvil` と `cast` で残高を見て送金し、手数料（ガス）を確かめる
- Solidity の小さなコントラクトを作って、チェーンに置き、呼び出す

## しくみ

### 取引とウォレット

**取引**は、「だれから、だれに、いくら」と、送る人の署名をまとめたデータです。署名があるので、秘密鍵を持つ本人しか、お金を動かせません（[02](02-signature.md) のしくみです）。

**ウォレット**は、秘密鍵をしまっておき、取引に署名する道具です。お金そのものはチェーンの上の記録で、ウォレットが持っているのは鍵だけです。

取引は、ブロックに入って初めて確かなものになります。ブロックに入った取引は、送った本人にも取り消せません。

### UTXO とアカウント

お金の記録のしかたには、2 つの型があります。

![図: alice が bob に 6 送る例。左の UTXO モデルでは、alice の 3 と 5 の出力を丸ごと使い、bob への 6 と alice へのおつり 2 の出力を作る。使った出力は二度と使えない。右のアカウントモデルでは、残高の表で alice を 8 から 2、bob を 0 から 6 にし、alice のナンスを 0 から 1 に進める。ナンス 0 の取引は二度と通らない](images/utxo-vs-account.svg)

| 型 | 記録のしかた | 使っている例 |
|---|---|---|
| **UTXO モデル** | 「まだ使われていない出力（Unspent Transaction Output）」を、硬貨のように 1 つずつ記録する。払うときは出力を丸ごと使い、おつりの出力を作る | ビットコイン |
| **アカウントモデル** | アドレスごとの残高を、表で記録する。払うときは、表の数を書きかえる | イーサリアム |

アカウントモデルでは、アドレスごとに、取引の通し番号を数えます。これも**ナンス**と呼びます。[04](04-mining.md) のマイニングのナンスとは別物ですが、どちらも「1 回だけ使う数（number used once）」という意味です。

### 二重支払い

紙のお金は、渡すと手元から消えます。でもデータは、写せば何度でも送れてしまいます。同じお金を 2 回使うことを、**二重支払い**と呼びます。

- UTXO モデルでは、使った出力は二度と使えません
- アカウントモデルでは、同じナンスの取引は 1 回しか通りません

ただし、同じお金を使う 2 つの取引が、別々の場所に同時に届くと、どちらが先かでもめます。それを決めるのが、みんなで 1 つにそろえたチェーンの順番です（[04](04-mining.md) と[ボス戦](boss.md)）。

### ガス

イーサリアムでは、取引を処理するのに要る計算の量を、**ガス**で数えます。手数料は「使ったガス × ガスの値段」です。送金だけの取引は、21,000 ガスを使います。

値段の単位には、**wei**（ウェイ）を使います。1 ETH は 10<sup>18</sup> wei です。

### スマートコントラクト

**スマートコントラクト**は、チェーンの上に置くプログラムです。置いたあとは、だれでも呼び出せて、書いたとおりにしか動きません。

| 呼び出し方 | 何をするか | ガス |
|---|---|---|
| 書きかえる呼び出し | 取引として送り、ブロックに記録する | かかる |
| 読むだけの呼び出し | ノードに聞くだけ。取引にならない | かからない |

イーサリアムのコントラクトは、**Solidity** という言葉で書くことが多いです。

> [!WARNING]
> この回の送金は、すべて手元の練習用のチェーンの中だけで行います。本物のネットワークにはつながりません。練習用のアカウントの秘密鍵は、だれでも知っている試験用の値です。本物のお金を入れると、だれにでも動かせてしまうので、練習の外では使いません。
>
> 知らない人から「このアドレスに送れば、増やして返す」「このサイトにウォレットをつないで」と言われたら、詐欺を疑いましょう。送った暗号資産は、取り消せません。

## やってみよう

### 手元のイーサリアムを起こす

**anvil** は、自分のコンピューターの中だけで動く、練習用のイーサリアムです。イーサリアムの道具の Foundry に入っています。

```bash
cd ~
anvil > ~/anvil.log 2>&1 &
until cast block-number > /dev/null 2>&1; do sleep 0.2; done
sed -n '/Available Accounts/,/Wallet/p' ~/anvil.log
```

```text
Available Accounts
==================

(0) 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266 (10000.000000000000000000 ETH)
(1) 0x70997970C51812dc3A010C7d01b50e0d17dc79C8 (10000.000000000000000000 ETH)
(2) 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC (10000.000000000000000000 ETH)
(3) 0x90F79bf6EB2c4f870365E785982E1f101E93b906 (10000.000000000000000000 ETH)
(4) 0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65 (10000.000000000000000000 ETH)
(5) 0x9965507D1a55bcC2695C58ba16FB37d819B0A4dc (10000.000000000000000000 ETH)
(6) 0x976EA74026E726554dB657fA54763abd0C3a0aa9 (10000.000000000000000000 ETH)
(7) 0x14dC79964da2C08b23698B3D3cc7Ca32193d9955 (10000.000000000000000000 ETH)
(8) 0x23618e81E3f5cdF7f54C3d65f7FBc0aBf5B21E8f (10000.000000000000000000 ETH)
(9) 0xa0Ee7A142d267C1f36714E4a8F75612F20a79720 (10000.000000000000000000 ETH)

Private Keys
==================

(0) 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
(1) 0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d
(2) 0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a
(3) 0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6
(4) 0x47e179ec197488593b187f80a00eb0da91f1b9d0b13f8733639f19c30a34926a
(5) 0x8b3a350cf5c34c9194ca85829a2df0ec3153be0318b5e2d3348e872092edffba
(6) 0x92db14e403b83dfe3df233f83dfa3a0d7096f21ca9b0d6d6b8d88b2b4ec1564e
(7) 0x4bbbf85ce3377467afe5d46f804f221813b2bb87f24d81f60f1fcdbf7cbf4356
(8) 0xdbda1821b80551c9d65939329250298aa3472ba22feea921c0cf5d620ea67b97
(9) 0x2a871d0798f97d79848a013d4936a73bf4cc922c825d33c1cf7073dff6d409c6

Wallet
```

1 行目の `&` で anvil を裏に回し、出力を `~/anvil.log` に書かせています。2 行目は「`cast block-number` が答えるまで、0.2 秒ずつ待つ」という意味です。`sed -n '/A/,/B/p'` は、A を含む行から B を含む行までを出します。

anvil は、練習用のアカウントを 10 個作り、それぞれに 10,000 ETH を入れて起きます。**ETH**（イーサ）は、イーサリアムのお金の単位です。

アカウント (0) を alice、(1) を bob、(2) を carol と呼ぶことにして、変数に入れます。

```bash
ALICE=0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
ALICE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
BOB=0x70997970C51812dc3A010C7d01b50e0d17dc79C8
CAROL=0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC
```

### アドレスを確かめる

alice の秘密鍵から公開鍵を出し、[02](02-signature.md) と同じ計算でアドレスを作ります。

```bash
pub=$(cast wallet public-key --private-key $ALICE_KEY)
echo "0x$(cast keccak "$pub" | cut -c 27-)"
```

```text
0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266
```

大文字と小文字のちがいを除いて、(0) のアドレスと同じです。anvil も、02 と同じ計算でアドレスを作っています。

### 残高を見る

```bash
cast block-number
cast balance --ether $ALICE
cast balance --ether $BOB
```

```text
0
10000.000000000000000000
10000.000000000000000000
```

`cast block-number` は、いちばん新しいブロックの番号です。まだ取引が無いので、ジェネシスブロックの 0 です。

### 送金する

alice から bob に、1 ETH を送ります。`--private-key` は署名に使う秘密鍵、`--value` は送る額です。

```bash
cast send --private-key $ALICE_KEY --value 1ether $BOB
```

長いので、一部だけ載せます。

```text
blockHash            0xc7ea314d0637cabd25a454b4ae13fcf91f59398c3a3ce2da0a4e523b61401d46
blockNumber          1
…
effectiveGasPrice    1000000001
from                 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
gasUsed              21000
…
status               1 (success)
transactionHash      0xce09985d94caad02fc26f64a68a95d3ae7ec58fa0ef5208c672d4f42052488dc
…
to                   0x70997970C51812dc3A010C7d01b50e0d17dc79C8
```

取引が #1 のブロックに入り（`blockNumber 1`）、うまくいきました（`status 1 (success)`）。`gasUsed` が使ったガス、`effectiveGasPrice` がガス 1 つの値段（wei）です。anvil は、取引が届くとすぐにブロックを作ります。

### 手数料を確かめる

```bash
cast balance --ether $BOB
cast balance --ether $ALICE
cast to-unit $((21000 * 1000000001)) ether
```

```text
10001.000000000000000000
9998.999978999999979000
0.000021000000021000
```

bob は 1 ETH 増えました。alice は、1 ETH と、手数料の 0.000021000000021 ETH が減りました。`cast to-unit` は、wei を ETH に直します。

### ブロックのつながりを見る

本物のイーサリアムのブロックも、[03](03-chain.md) と同じく、前のブロックのハッシュでつながっています。

```bash
cast block 0 --field hash
cast block 1 --field parentHash
```

```text
0x42e02cbce458a473e918e947973a62e47ff4fbcd7d6ece1f05468e48cccd2375
0x42e02cbce458a473e918e947973a62e47ff4fbcd7d6ece1f05468e48cccd2375
```

ブロック #1 の `parentHash`（親のハッシュ）が、#0 のハッシュと同じです。ブロックのハッシュには時刻も入るので、値は起こすたびに変わります。

### 二重支払いを試す

alice のナンス（送った取引の数）を見ます。

```bash
cast nonce $ALICE
```

```text
1
```

ナンス 1 を自分で指定して、bob に 1 ETH を送ります。

```bash
cast send --private-key $ALICE_KEY --nonce 1 --value 1ether $BOB > /dev/null
```

同じナンス 1 で、今度は carol に送ろうとします。同じお金をもう一度使おうとするのと同じです。

<!-- doctest: fails -->
```bash
cast send --private-key $ALICE_KEY --nonce 1 --value 1ether $CAROL
```

```text
Error: server returned an error response: error code -32003: nonce too low
```

「ナンスが小さすぎる（もう使った）」と断られました。carol の残高を見ると、増えていません。

```bash
cast balance --ether $CAROL
```

```text
10000.000000000000000000
```

### コントラクトを作る

1 ずつ数を増やすだけの、小さなコントラクトを作ります。**forge** は、Foundry に入っている、コントラクトを作る道具です。

```bash
mkdir -p ~/counter/src
cd ~/counter
cat > foundry.toml <<'EOF'
[profile.default]
solc = "/usr/local/bin/solc"
offline = true
EOF
cat > src/Counter.sol <<'EOF'
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Counter {
    uint256 public count;

    function increment() public {
        count += 1;
    }
}
EOF
forge build
```

```text
Compiling 1 files with Solc 0.8.39
Solc 0.8.39 finished in 4.90ms
Compiler run successful!
```

`foundry.toml` は forge の設定です。コンパイラー（Solidity をイーサリアムが動かせる形に直す道具）に、入っている `solc` を使い、ネットから取りに行かないようにしています。

| 行 | 意味 |
|---|---|
| `pragma solidity ^0.8.20;` | 0.8.20 以上の Solidity で書いた、という宣言 |
| `uint256 public count;` | 0 以上の整数をしまう場所。`public` で、読み出す関数が自動で作られる |
| `function increment() public` | だれでも呼べる関数。`count` を 1 増やす |

### チェーンに置く

コントラクトをチェーンに置くことを、**デプロイ**と呼びます。デプロイも、取引の 1 つです。`--broadcast` を付けないと、試すだけで送りません。

```bash
forge create src/Counter.sol:Counter --private-key $ALICE_KEY --broadcast | tee deploy.txt
COUNTER=$(sed -n 's/^Deployed to: //p' deploy.txt)
```

```text
No files changed, compilation skipped
Deployer: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Deployed to: 0x9fE46736679d2D9a65F0992F2272dE9f3c7fa6e0
Transaction hash: 0xa0e4689b0150a4cfab623c23ad723e0aac65e72aa1627975743fa93862b029b8
```

`Deployed to` が、コントラクトのアドレスです。`tee` は、出力を画面に出しながらファイルにも書きます。その行からアドレスだけを取り出して、`COUNTER` に入れました。

### 呼び出す

`cast call` は読むだけの呼び出し、`cast send` は書きかえる呼び出しです。`"count()(uint256)"` は「引数の無い `count` を呼び、整数を受け取る」という意味です。

```bash
cast call $COUNTER "count()(uint256)"
cast send $COUNTER "increment()" --private-key $ALICE_KEY | grep -E '^(gasUsed|status)'
cast call $COUNTER "count()(uint256)"
cast send $COUNTER "increment()" --private-key $ALICE_KEY | grep -E '^(gasUsed|status)'
cast call $COUNTER "count()(uint256)"
```

```text
0
gasUsed              43517
status               1 (success)
1
gasUsed              26417
status               1 (success)
2
```

`increment` を呼ぶたびに、`count` が増えました。1 回目のほうがガスを多く使っているのは、空だった場所に初めて数を書きこんだからです。読むだけの `cast call` は、取引にならないので、ガスがかかりません。

### 片付ける

裏で動かしている anvil を止めます。

```bash
kill %1
```

## ミッション：コントラクトに合言葉を刻め

`lab start` で、anvil が起こし直され、掲示板のコントラクトが置かれます。`~/missions/blockchain-05/order.txt` に書いてあるアカウントから、掲示板の `write` を呼んで、合言葉を書き込みましょう。掲示板の中身は `Board.sol` で読めます。

```bash
lab start blockchain-05
```

書き込めたら、採点します。

<!-- doctest: fails -->
```bash
lab check blockchain-05
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint blockchain-05` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`cd ~/missions/blockchain-05` で作業場所に入り、`cat order.txt` と `cat Board.sol` を見ましょう。掲示板のアドレス・書き込むアカウントの番号・合言葉・関数の形が分かります。

</details>

<details markdown="1">
<summary>答えの例</summary>

注文と、コントラクトの中身を見ます。

```bash
cd ~/missions/blockchain-05
cat order.txt
cat Board.sol
```

```text
掲示板: 0x700b6A60ce7EaaEA56F065753d8dcB9653dbAD35
アカウント: 3
合言葉: b613d9c8
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// だれでも 1 つの文を書き込める掲示板。最後に書き込んだ人のアドレスも残る
contract Board {
    string public message;
    address public author;

    function write(string calldata text) external {
        message = text;
        author = msg.sender;
    }
}
```

`write` は、文字（`string`）を 1 つ受け取ります。`msg.sender` は「呼び出したアカウント」なので、だれが書いたかも残ります。

アカウント 3 の秘密鍵は、anvil が起きたときの記録 `anvil.log` にあります。

```bash
sed -n '/Private Keys/,/Wallet/p' anvil.log
```

番号と合言葉は毎回変わるので、ここでは `order.txt` と `anvil.log` から取り出して、変数に入れます。`sed -n 's/^掲示板: //p'` は、`掲示板: ` で始まる行から、その後ろだけを出します。

```bash
board=$(sed -n 's/^掲示板: //p' order.txt)
n=$(sed -n 's/^アカウント: //p' order.txt)
word=$(sed -n 's/^合言葉: //p' order.txt)
key=$(sed -n '/Private Keys/,/Wallet/p' anvil.log | grep "^($n) " | cut -d' ' -f2)
cast send "$board" "write(string)" "$word" --private-key "$key" > /dev/null
cast call "$board" "message()(string)"
lab check blockchain-05
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| `anvil` | 手元だけで動く、練習用のイーサリアムを起こす |
| `cast balance --ether アドレス` | 残高を ETH で見る |
| `cast send --private-key 鍵 --value 額 アドレス` | 送金する |
| `cast nonce アドレス` | 送った取引の数（ナンス）を見る |
| `forge build` / `forge create … --broadcast` | コントラクトをコンパイルする / チェーンに置く |
| `cast call` / `cast send` | コントラクトを読むだけで呼ぶ / 書きかえる取引で呼ぶ |
| 取引・ウォレット | 署名付きの送金の記録 / 秘密鍵をしまって署名する道具 |
| UTXO・アカウント | 出力を硬貨のように記録する型 / 残高を表で記録する型 |
| 二重支払い | 同じお金を 2 回使うこと |
| ガス | 取引の計算の量。手数料は「使ったガス × 値段」 |
| スマートコントラクト | チェーンの上に置く、だれでも呼べるプログラム |

[ボス戦へ →](boss.md)
