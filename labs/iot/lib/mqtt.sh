# shellcheck shell=bash
# IoT のミッションの setup.sh・check.sh が、lab/lib/mission.sh のあとに読む
MQTT_HOST=mqtt

# TOPIC と、その下にある保持メッセージを、すべて消す
clear_retained() {
  mosquitto_sub -h "$MQTT_HOST" -t "$1/#" --remove-retained -W 1 >/dev/null 2>&1 || true
}

# TOPIC の保持メッセージの中身を出す。無ければ何も出さない
retained() {
  local line
  line="$(mosquitto_sub -h "$MQTT_HOST" -t "$1" -F '%r %p' -C 1 -W 1 2>/dev/null)" || return 0
  if [[ "$line" == "1 "* ]]; then
    printf '%s\n' "${line#1 }"
  fi
}

# 同じプログラムを学ぶ人がほかのターミナルで動かしていると、採点の値が混ざるので、止めてもらう
refuse_if_running() {
  if pgrep -u "$LAB_USER" -f "python.*$1" >/dev/null; then
    fail "$1 が、ほかのターミナルで動いています。止めてから、もう一度 lab check $MISSION_ID を打ってください"
  fi
}

# 学ぶ人のプログラムを、作業場所で裏に動かす。PID は LEARNER_PID、出力は LEARNER_LOG に入る。
# setpriv は exec するので、LEARNER_PID がプログラムそのものになり、kill -9 で電源を切ったようにできる
start_learner() {
  LEARNER_LOG="$(mktemp)"
  (cd "$WORK_DIR" && exec setpriv --reuid="$LAB_USER" --regid="$LAB_USER" --init-groups \
    env HOME="$LAB_HOME" PYTHONUNBUFFERED=1 "$@") >"$LEARNER_LOG" 2>&1 </dev/null &
  LEARNER_PID=$!
}

# 止まったあとも、シェルが片付けるまではゾンビ（Z）として残り、kill -0 では見分けられない
learner_alive() {
  local state
  [ -n "${LEARNER_PID:-}" ] || return 1
  state="$(ps -o stat= -p "$LEARNER_PID" 2>/dev/null)" || return 1
  [[ "$state" != Z* ]]
}

# 学ぶ人のプログラムの、最後の 1 行（エラーの知らせに使う）
learner_output() {
  tail -n 1 "$LEARNER_LOG"
}

# start_learner で動かしたものを、電源を切るように、いきなり止める
stop_learner() {
  if [ -n "${LEARNER_PID:-}" ]; then
    kill -9 "$LEARNER_PID" 2>/dev/null || true
    wait "$LEARNER_PID" 2>/dev/null || true
    LEARNER_PID=""
  fi
}
