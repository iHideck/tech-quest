.DEFAULT_GOAL := help

# 確かめるコース。例: make test COURSE=linux
COURSE ?=

.PHONY: help
help: # 使えるコマンドを表示する
	@grep -E '^[a-zA-Z_-]+:.*?# .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?# "}; {printf "\033[36m%-14s\033[0m %s\n", $$1, $$2}'

.PHONY: start
start: # 練習用の Linux を起こす（初めては数分かかる）
	docker compose up -d --build

.PHONY: enter
enter: # 練習用の Linux に入る（出るときは exit）
	docker compose exec lab bash

.PHONY: stop
stop: # 練習用の Linux を止める（ファイルと進み具合は残る）
	docker compose stop

.PHONY: reset
reset: # ホームのファイルを消して、まっさらに戻す（進み具合は残る）
	docker compose down -v --remove-orphans

.PHONY: setup
setup: # 教材を書く道具を入れる（uv が要る）
	uv sync

.PHONY: check
check: # 教材の形・サイトのビルド・lab コマンドのテスト・書式を確かめる（Docker は要らない）
	uv run python scripts/check_docs.py $(COURSE)
	uv run zensical build --strict
	uv run pytest -q
	uv run ruff check .
	uv run ruff format --check .

.PHONY: test
test: # ミッションと教材のコマンドを、まっさらなコンテナで流して確かめる（COURSE=linux で絞れる）
	scripts/test.sh $(COURSE)

.PHONY: serve-site
serve-site: # サイトを http://127.0.0.1:8000 で開く（止めるのは Ctrl+C）
	uv run zensical serve

.PHONY: build-site
build-site: # サイトを site/ に書き出す
	uv run zensical build --strict
