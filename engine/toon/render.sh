#!/bin/bash
# render.sh ASSETDIR FIRST LAST [THREADS]  - frames FIRST..LAST in pieces of 24; finished pieces are kept, so it can continue after a stop
A="$1"; TH="${4:-7}"; SPP="${SPP:-24}"; mkdir -p "$A/parts"
for ((a=$2; a<=$3; a+=24)); do
  b=$((a+23)); [ $b -gt $3 ] && b=$3; o="$A/parts/$(printf %05d $a).mp4"; [ -f "$o" ] && continue
  s=$(date +%s); "${FILM:-$A/film}" "$A" $a $b 1080 1920 0.5 $SPP $TH 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p "$o.tmp.mp4" && mv "$o.tmp.mp4" "$o" && echo "frames $a-$b: $(( $(date +%s)-s )) s"
done
