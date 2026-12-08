#!/usr/bin/env bash
# Pull rendered factory videos from the `videos` branch and extract what a reviewer needs to "watch" them from stills:
# first-3-second frames (the stop-scroll moment), a 4x4 contact sheet (one frame per 2.5 s), the last frame, duration and loudness.
# Usage: tools/factory/watch.sh <out_dir> f046-venus-day-year [f044-pronghorn-speed ...]   (media stays out of git)
set -euo pipefail
out=$1; shift; mkdir -p "$out"
for id in "$@"; do
  d="$out/$id"; mkdir -p "$d"
  curl -sSfL -o "$d/video.mp4" "https://raw.githubusercontent.com/xexino/AI-Project/videos/factory/$id.mp4"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$d/video.mp4")
  ffmpeg -v error -y -i "$d/video.mp4" -vf "fps=1/2.5,scale=270:-1,tile=4x4" -frames:v 2 "$d/sheet_%d.jpg"
  for t in 0 0.7 1.5 3; do ffmpeg -v error -y -ss "$t" -i "$d/video.mp4" -frames:v 1 -vf scale=540:-1 "$d/hook_$t.jpg"; done
  ffmpeg -v error -y -sseof -1.5 -i "$d/video.mp4" -frames:v 1 -vf scale=540:-1 "$d/end.jpg"
  lufs=$(ffmpeg -nostats -i "$d/video.mp4" -af ebur128 -f null - 2>&1 | awk '/^ +I:/{print $2; exit}')
  echo "$id duration=${dur}s loudness=${lufs}LUFS frames=$d"
done
