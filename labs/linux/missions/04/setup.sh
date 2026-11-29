#!/usr/bin/env bash
# 5 つの仕事のプロセスを起こし、そのうち 1 つ（毎回ちがう）を、CPU を食い続ける暴走にする
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

state="/var/lib/lab/$MISSION_ID"
pkill -KILL -f -- "$WORK_DIR/bin/" || true
reset_workdir
rm -rf "$state"
install -d -m 700 "$state"

names=(mailer indexer resizer uploader reporter)
runaway="$(shuf -n 1 -e "${names[@]}")"
install -d -o "$LAB_USER" -g "$LAB_USER" "$WORK_DIR/bin" "$WORK_DIR/logs"
for name in "${names[@]}"; do
  role=worker
  [ "$name" = "$runaway" ] && role=runaway
  install -m 755 -o "$LAB_USER" -g "$LAB_USER" "$MISSION_DIR/job.py" "$WORK_DIR/bin/$name"
  install -m 644 -o "$LAB_USER" -g "$LAB_USER" /dev/null "$WORK_DIR/logs/$name.log"
  # sudo だと、lab start を打った端末に結び付いて、端末を閉じたときに一緒に止まることがある
  setpriv --reuid="$LAB_USER" --regid="$LAB_USER" --init-groups \
    env ROLE="$role" TIRED_MARK="$WORK_DIR/.tired" \
    setsid -f "$WORK_DIR/bin/$name" >>"$WORK_DIR/logs/$name.log" 2>&1 </dev/null
done

for name in "${names[@]}"; do
  pid=""
  for _ in $(seq 50); do
    pid="$(pgrep -u "$LAB_USER" -x "$name" || true)"
    [ -n "$pid" ] && break
    sleep 0.1
  done
  [ -n "$pid" ] || fail "$name を起こせませんでした"
  role=worker
  [ "$name" = "$runaway" ] && role=runaway
  printf '%s %s %s\n' "$name" "$pid" "$role" >>"$state/jobs"
done

# %CPU は「使った時間 ÷ 起きてからの時間」なので、起きた直後は立ち上がりの分が大きく出る。落ち着いてから渡す
sleep 2
