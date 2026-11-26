#!/bin/zsh
# 重啟本分支 API（127.0.0.1:5051），帶上寫入金鑰。
# 從另一個 session 的 scratchpad 複製到這裡保存（2026-11-26）；只改了 log 路徑。
# 連線字串沿用目前 5051 行程的（開發庫 5442）；WORLDLINE_API_KEY 從 world_line/.env 讀，不會印出。
set -e
API=/Users/jack755051/Project/private/world_line-battle-demo/backend/src/WorldLine.Api
ENVF=/Users/jack755051/Project/private/world_line/.env
P1=$(lsof -ti tcp:5051 -sTCP:LISTEN | head -1)
CS=$(ps eww -o command= -p $P1 | tr ' ' '\n' | grep '^ConnectionStrings__WorldLine=' | cut -d= -f2-)
K=$(grep '^WORLDLINE_API_KEY=' $ENVF | cut -d= -f2-)
[[ $CS == *"Port=5442"* ]] || { echo "連線字串不是 5442，停止"; exit 1; }
[[ -n $K ]] || { echo "找不到 WORLDLINE_API_KEY"; exit 1; }
kill $P1; sleep 2
cd $API
ASPNETCORE_ENVIRONMENT=Development WORLDLINE_API_KEY="$K" ConnectionStrings__WorldLine="$CS" \
  nohup dotnet bin/Debug/net10.0/WorldLine.Api.dll --urls http://127.0.0.1:5051 \
  > "${LOG:-/private/tmp/worldline-api5051.log}" 2>&1 &
disown
sleep 8
curl -s -o /dev/null -w "5051 回應 %{http_code}\n" http://127.0.0.1:5051/api/v1/regimes/01a18e71-cb9b-790b-8f4b-671d0e7359bc/alignments
