#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

state="/var/lib/lab/$MISSION_ID"
[ -f "$state/port" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
mountpoint -q "$WORK_DIR" || fail "お店のディスク（$WORK_DIR）が見つかりません。lab reset $MISSION_ID でやり直してください"
port="$(cat "$state/port")"
code="$(cat "$state/code")"

free_kb="$(df --output=avail -k "$WORK_DIR" | tail -n 1 | tr -d ' ')"
[ "$free_kb" -ge 1024 ] || fail "お店のディスク（$WORK_DIR）がいっぱいです。大きなファイルを探しましょう（df -h、ls -lh）"
ok "お店のディスクに空きがあります"

conf="$WORK_DIR/shop.conf"
[ -f "$conf" ] || fail "shop.conf がありません。lab reset $MISSION_ID でやり直してください"
cmp -s "$conf" "$state/shop.conf" || fail "shop.conf の中身が変わっています。権限だけを直します。lab reset $MISSION_ID でやり直してください"
as_learner test -r "$conf" || fail "お店（$LAB_USER）が shop.conf を読めません。持ち主と権限を見ましょう（ls -l shop.conf）"
[ $((8#$(stat -c %a "$conf") & 2)) -eq 0 ] || fail "shop.conf を、だれでも書きかえられます。ほかの人の w を外しましょう"
ok "お店が shop.conf を読めます"

if pgrep -x old-shop-keeper >/dev/null; then
  fail "古いお店を起こし直す見張り係が、まだ動いています。終わらせても生き返るなら、親を探しましょう（pstree -p）"
fi
if pgrep -f -- "--directory /opt/old-shop" >/dev/null; then
  fail "古いお店が、まだポート $port を使っています（ps aux | grep $port）"
fi
ok "ポート $port をふさいでいた古いお店を片付けました"

page="$(curl -fs --max-time 3 "http://127.0.0.1:$port/" || true)"
grep -qF "$code" <<<"$page" || fail "お店がまだ開いていません。$WORK_DIR/start.sh で開店しましょう"
ok "お店が開きました。$(grep -o '本日のおすすめ[^<]*' <<<"$page")"
