#!/usr/bin/env bash
# Kiểm tra file video đã xuất trước khi báo xong.
#   scripts/kiem_tra.sh ra7/Video.mp4 [mốc giây ...]
# In: khổ hình, số hình/giây, thời lượng, có tiếng không, đoạn đen > 0.5s, độ to (LUFS).
# Nếu đưa mốc giây: chụp khung ở từng mốc, ghép thành một ảnh trong thư mục tạm (không bỏ vào thư mục bàn giao)
# để soi chữ, người, viền đen. Đặt KT_RA=<đường_dẫn.jpg> nếu muốn lưu chỗ khác.
set -euo pipefail
f="$1"; shift || true
info=$(ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of csv=p=0 "$f" | tr '\n' ' ')
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
# bỏ qua đoạn đen ở đầu/cuối (mờ từ đen / về đen cố ý), chỉ báo đoạn đen nằm giữa video
den=$(ffmpeg -nostdin -hide_banner -i "$f" -vf blackdetect=d=0.5:pix_th=0.05 -an -f null - 2>&1 | grep -o 'black_start:[0-9.]* black_end:[0-9.]*' \
  | python3 -c "import sys
d=$dur
for l in sys.stdin:
    a,b=(float(x.split(':')[1]) for x in l.split())
    if a>0.1 and b<d-0.1: print(f'{a:.2f}-{b:.2f}s', end=' ')" || true)
lufs=$(ffmpeg -nostdin -hide_banner -i "$f" -af ebur128 -vn -f null - 2>&1 | grep -A1 'Integrated' | tail -1 | xargs || true)
echo "File : $f"
echo "Thông số: $info"
echo "Đoạn đen giữa video: ${den:-không có}"
echo "Độ to: ${lufs:-?} (nên -14 đến -16 LUFS; lệch nhiều thì chỉnh volume nhạc trong edl.json rồi xuất lại)"
if [ "$#" -gt 0 ]; then
  tmp=$(mktemp -d); args=(); i=0
  for t in "$@"; do ffmpeg -nostdin -v error -y -ss "$t" -i "$f" -frames:v 1 -vf scale=480:-2 "$tmp/$i.png"; args+=(-i "$tmp/$i.png"); i=$((i+1)); done
  out="${KT_RA:-$tmp/kiemtra.jpg}"
  if [ "$i" -gt 1 ]; then ffmpeg -nostdin -v error -y "${args[@]}" -filter_complex "hstack=inputs=$i" "$out"; else cp "$tmp/0.png" "${out%.jpg}.png"; out="${out%.jpg}.png"; fi
  echo "Khung kiểm tra (mốc: $*): $out"
fi
