#!/bin/bash
# 给成片加底部进度条：已播放不透明，未播放半透明，带章节刻度
# 用法: ./add_progress_bar.sh <输入.mp4> <输出.mp4> [总秒数=600]
set -euo pipefail
IN="$1"; OUT="$2"; DUR="${3:-600}"
FF="${FFMPEG:-/opt/homebrew/bin/ffmpeg}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
"$FF" -y -loglevel error -f lavfi -i "color=c=0x78C8FF:s=1920x12" -frames:v 1 "$TMP/bar.png"
# 章节刻度: 1:30 / 6:30 / 7:45 占 600s 的比例
DRAW="drawbox=x=0:y=1068:w=iw:h=12:color=0xFFFFFF@0.16:t=fill"
for p in 0.15 0.65 0.775; do
  DRAW="$DRAW,drawbox=x=iw*$p:y=1068:w=3:h=12:color=0x0B0F14@0.85:t=fill"
done
"$FF" -y -loglevel error -i "$IN" -i "$TMP/bar.png" -filter_complex \
"[0:v]$DRAW[bg];\
[1:v]loop=loop=-1:size=1:start=0,setpts=N/30/TB,format=rgba,colorchannelmixer=aa=0.95[bar];\
[bg][bar]overlay=x=-1920+1920*t/${DUR}:y=1068:eval=frame:shortest=1,format=yuv420p[out]" \
-map "[out]" -map "0:a?" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
echo "OK -> $OUT"
