#!/usr/bin/env bash
# anvil を起こし直し、掲示板のコントラクトを置く。書き込むアカウントと合言葉は毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

rpc=http://127.0.0.1:8545
# anvil の (9) の鍵。anvil が起きるたびに表示する、試験用に公開されている値
deployer_key=0x2a871d0798f97d79848a013d4936a73bf4cc922c825d33c1cf7073dff6d409c6

pkill -x anvil || true
for _ in $(seq 1 50); do
  pgrep -x anvil >/dev/null || break
  sleep 0.2
done

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"

# lab が setup.sh の終わりを待てるよう、anvil を別のセッションで起こし、出力をファイルに向ける
setsid anvil >"$WORK_DIR/anvil.log" 2>&1 </dev/null &
for _ in $(seq 1 100); do
  cast block-number --rpc-url "$rpc" >/dev/null 2>&1 && break
  sleep 0.2
done
cast block-number --rpc-url "$rpc" >/dev/null

project="$secret/project"
install -d "$project/src"
cp "$MISSION_DIR/Board.sol" "$project/src/Board.sol"
printf '[profile.default]\nsolc = "/usr/local/bin/solc"\noffline = true\n' >"$project/foundry.toml"
(cd "$project" && forge build --quiet)
board="$(cd "$project" && forge create src/Board.sol:Board --rpc-url "$rpc" --private-key "$deployer_key" --broadcast --json | jq -r .deployedTo)"

account=$((RANDOM % 8 + 1))
word="$(openssl rand -hex 4)"
sed -n '/Available Accounts/,/Private Keys/p' "$WORK_DIR/anvil.log" | grep "^(${account}) " | cut -d' ' -f2 >"$secret/author"
echo "$word" >"$secret/word"
echo "$board" >"$secret/board"

cp "$MISSION_DIR/Board.sol" "$WORK_DIR/Board.sol"
cat >"$WORK_DIR/order.txt" <<EOF
掲示板: $board
アカウント: $account
合言葉: $word
EOF
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
echo "anvil を $rpc で起こし、掲示板のコントラクトを置きました"
