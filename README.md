# テッククエスト

エンジニアが仕事で使う 6 つの技術を、図で理解して、コマンドを打って体験し、ミッションで腕だめしする教材です。

サイト: https://ihideck.github.io/tech-quest/

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/iHideck/tech-quest?quickstart=1)

## できること

| コース | 学ぶこと |
|---|---|
| [🐧 Linux](docs/linux/README.md) | ファイル・テキスト処理・権限・プロセス・シェルスクリプト |
| [🌐 TCP/IP ネットワーク](docs/network/README.md) | 層とパケット・IP アドレス・ルーティング・TCP と UDP・DNS と HTTP |
| [🤖 機械学習・AI](docs/ai/README.md) | 学習のしくみ・勾配降下・分類・ニューラルネット・LLM |
| [🦾 フィジカルAI](docs/physical-ai/README.md) | センサー・PID 制御・経路計画・ロボットの学習 |
| [📡 IoT・MQTT](docs/iot/README.md) | Pub/Sub・トピック・QoS・デバイスを作る・安全 |
| [🔗 ブロックチェーン・暗号資産](docs/blockchain/README.md) | ハッシュ・電子署名・チェーン・マイニング・取引 |

- どのレッスンも「図でしくみを知る → コマンドを打って試す → ミッションに挑む」の順に進みます
- ミッションは `lab check` が採点します。各コースの最後には、学んだことを全部使うボス戦があります
- コマンドは練習用の Linux（コンテナ）の中で打つので、壊しても `make reset` で元に戻せます
- サイトでは、コースごとに触って動かせる図で遊べます

## 準備

| 道具 | 何に使うか |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | 練習用の Linux を動かす。上の Codespaces のボタンから始めるなら要らない |
| [uv](https://docs.astral.sh/uv/) | 教材を書く人だけ。サイトのビルドと検査に使う |

`make start` が通れば、学ぶ準備はそろっています。

## 動かす・確かめる

| コマンド | 何をするか |
|---|---|
| `make start` | 練習用の Linux を起こす（初めては数分かかる） |
| `make enter` | 練習用の Linux に入る。中では `lab` でミッションに挑める |
| `make stop` | 止める。作ったファイルと進み具合は残る |
| `make reset` | ホームのファイルを消して、まっさらに戻す |
| `make check` | 教材の形・サイトのビルド・lab コマンドのテストを流す |
| `make test` | ミッションと教材のコマンドを、まっさらなコンテナで流して確かめる（`COURSE=linux` で絞れる） |
| `make serve-site` | サイトを http://127.0.0.1:8000 で開く |

## ドキュメント

| ファイル | 内容 |
|---|---|
| [docs/start.md](docs/start.md) | 始め方（Codespaces・Docker Desktop）と、lab コマンドの使い方 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 教材の書き方（レッスン・図・ミッション・遊べる図） |

## ライセンス

[MIT](LICENSE)
