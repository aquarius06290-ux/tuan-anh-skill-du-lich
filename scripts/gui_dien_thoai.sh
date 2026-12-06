#!/usr/bin/env bash
# CHỈ chạy khi người dùng bảo "gửi sang thiết bị / điện thoại". Bình thường chỉ giao bản dài.
# Nén 2 lượt và chia video thành các phần dưới 30MB (giới hạn gửi file), mỗi phần ~53 giây.
#   scripts/gui_dien_thoai.sh ra7/_Video_goc.mp4 ra7/gui_dt TenNgan
# Ra: ra7/gui_dt/TenNgan_Phan1.mp4, _Phan2.mp4 ... (nên dùng bản gốc chất lượng cao có "_" ở đầu tên).
set -euo pipefail
in="$1"; out="$2"; ten="${3:-Video}"; mkdir -p "$out"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
n=$(python3 -c "import math;print(max(1,math.ceil($dur/54)))")
seg=$(python3 -c "print(round($dur/$n+0.01,3))")
log=$(mktemp -d)
for ((i=1;i<=n;i++)); do
  ss=$(python3 -c "print(round(($i-1)*$seg,3))")
  ( ffmpeg -nostdin -hide_banner -loglevel error -y -ss "$ss" -t "$seg" -i "$in" -c:v libx264 -b:v 3900k -preset slow -pass 1 -passlogfile "$log/p$i" -an -f null /dev/null &&
    ffmpeg -nostdin -hide_banner -loglevel error -y -ss "$ss" -t "$seg" -i "$in" -c:v libx264 -b:v 3900k -preset slow -pass 2 -passlogfile "$log/p$i" \
      -c:a aac -b:a 128k -movflags +faststart "$out/${ten}_Phan$i.mp4" || echo "LỖI phần $i" ) &
done
wait
echo "Cần $n phần."
for f in "$out/${ten}"_Phan*.mp4; do
  sz=$(stat -f%z "$f"); echo "$f  $((sz/1048576))MB$([ "$sz" -gt 31457280 ] && echo '  ← VƯỢT 30MB, giảm -b:v')"
done
