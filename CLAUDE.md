# tech-quest

エンジニア向けの技術を、図とコマンドとミッションで学ぶ教材のリポジトリ。

## 決まり

- 教材（レッスン・図・ミッション・遊べる図）を書く・直すときは、[CONTRIBUTING.md](CONTRIBUTING.md) に従う
- 教材を変えたら、`make check COURSE=<コース>` と `make test COURSE=<コース>` が通ってから PR にする
- 図を描いたら、`scripts/render-svg.sh` で PNG にして、目で確かめる
- 教材の文は、GitHub の画面とサイトの両方で読めるようにする
