# shellcheck shell=bash
# ミッションの setup.sh・check.sh・solve.sh が最初に読む。lab が次の環境変数を渡す
#   MISSION_ID  WORK_DIR（作業場所）  MISSION_DIR（このミッションのフォルダ）
#   LAB_USER  LAB_HOME  LABS_DIR（/workspace/labs）
# setup.sh と check.sh は root で、solve.sh は学ぶ人として動く
set -euo pipefail

# check.sh で、クリアでない理由と直し方を伝えて終わる
fail() {
  printf '❌ %s\n' "$*"
  exit 1
}

# check.sh で、できている点を伝える
ok() {
  printf '✅ %s\n' "$*"
}

# 学ぶ人として動かす
as_learner() {
  if [ "$(id -u)" -eq 0 ]; then
    sudo -u "$LAB_USER" -H -- "$@"
  else
    "$@"
  fi
}

# 作業場所を空にして、学ぶ人のものとして作り直す
reset_workdir() {
  rm -rf "$WORK_DIR"
  install -d -o "$LAB_USER" -g "$LAB_USER" "$WORK_DIR"
}

# 作業場所が無ければ、lab start を案内して終わる
require_workdir() {
  [ -d "$WORK_DIR" ] || fail "作業場所 ${WORK_DIR/#$LAB_HOME/\~} がありません。lab start $MISSION_ID で準備してください"
}
