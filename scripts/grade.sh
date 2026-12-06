#!/bin/bash
# Chỉnh màu kiểu reel du lịch núi rừng (xanh lá ngả vàng, trời xanh cyan, áo đỏ/cam nổi).
# Dùng: grade.sh <vao.mp4> <ra.mp4> [preset] [cuong_do 0..1]
#   preset: tuoi (mặc định, ban ngày núi/ruộng) | nang (hoàng hôn, giữ ấm) | nhe (cảnh đã đẹp sẵn, chỉ tăng nhẹ)
#           phimsang (điện ảnh nhưng vẫn sáng, trong: tách màu xanh–cam nhẹ, viền tối nhẹ, hạt phim mịn; người dùng ưng hơn dienanh)
#           dienanh (kiểu phim: bớt rực, đen hơi bạc, tối ngả xanh – sáng ngả cam, viền tối nhẹ, hạt phim)
# Thêm biến PREVIEW=1 để chỉ xuất ảnh trước/sau ở giữa clip (nhanh, để duyệt).
set -e
IN="$1"; OUT="$2"; P="${3:-tuoi}"; K="${4:-1}"
[ -z "$IN" ] || [ -z "$OUT" ] && { echo "Dùng: grade.sh vao.mp4 ra.mp4 [tuoi|nang|nhe|dienanh|phimsang] [0..1]"; exit 1; }
s(){ awk -v a="$1" -v b="$2" -v k="$K" 'BEGIN{printf "%.3f", a+(b-a)*k}'; }   # nội suy theo cường độ
case "$P" in
  tuoi) F="eq=contrast=$(s 1 1.10):saturation=$(s 1 1.25):gamma=$(s 1 0.97),vibrance=intensity=$(s 0 0.30),selectivecolor=greens=$(s 0 -0.22) 0 $(s 0 0.06) 0:yellows=$(s 0 -0.08) 0 $(s 0 0.08) 0:blues=$(s 0 0.12) 0 $(s 0 -0.08) 0:cyans=$(s 0 0.10) 0 0 0:reds=0 $(s 0 0.04) $(s 0 0.06) 0,unsharp=5:5:$(s 0 0.5)" ;;
  nang) F="eq=contrast=$(s 1 1.08):saturation=$(s 1 1.18),vibrance=intensity=$(s 0 0.22),colorbalance=rh=$(s 0 0.05):bh=$(s 0 -0.04):bs=$(s 0 0.03),selectivecolor=reds=0 $(s 0 0.05) $(s 0 0.08) 0,unsharp=5:5:$(s 0 0.4)" ;;
  dienanh) F="eq=contrast=$(s 1 1.06):saturation=$(s 1 0.86),curves=all='0/$(s 0 0.045) 0.25/$(s 0.25 0.24) 0.5/$(s 0.5 0.52) 0.75/$(s 0.75 0.78) 1/$(s 1 0.96)',colorbalance=rs=$(s 0 -0.05):gs=$(s 0 0.01):bs=$(s 0 0.07):rm=$(s 0 0.025):bm=$(s 0 -0.015):rh=$(s 0 0.05):gh=$(s 0 0.015):bh=$(s 0 -0.05),vignette=angle=$(s 0 0.35),noise=c0s=$(s 0 6):c0f=t+u" ;;
  phimsang) F="eq=contrast=$(s 1 1.06):saturation=$(s 1 1.12):gamma=$(s 1 0.98),vibrance=intensity=$(s 0 0.18),curves=all='0/$(s 0 0.015) 0.25/$(s 0.25 0.235) 0.5/$(s 0.5 0.505) 0.75/$(s 0.75 0.775) 1/$(s 1 0.975)',colorbalance=rs=$(s 0 -0.04):bs=$(s 0 0.05):rm=$(s 0 0.015):bm=$(s 0 -0.01):rh=$(s 0 0.04):gh=$(s 0 0.01):bh=$(s 0 -0.04),selectivecolor=greens=$(s 0 -0.15) 0 $(s 0 0.05) 0:cyans=$(s 0 0.08) 0 0 0,vignette=angle=$(s 0 0.28),noise=c0s=$(s 0 4):c0f=t+u" ;;
  nhe)  F="eq=contrast=$(s 1 1.05):saturation=$(s 1 1.10),vibrance=intensity=$(s 0 0.15),unsharp=5:5:$(s 0 0.3)" ;;
  *) echo "preset không có: $P"; exit 1;;
esac
# EXTRA="<bộ lọc ffmpeg>" để phủ thêm sau preset, ví dụ lớp ấm–xanh nhẹ của bản điện ảnh sáng (xem SKILL.md).
[ -n "$EXTRA" ] && F="$F,$EXTRA"
if [ "$PREVIEW" = "1" ]; then
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN"); T=$(awk -v d="$D" 'BEGIN{print d/2}')
  ffmpeg -hide_banner -loglevel error -y -ss "$T" -i "$IN" -frames:v 1 -filter_complex "[0]split[a][b];[b]$F[g];[a][g]hstack,scale=1080:-2" "$OUT"
  echo "Ảnh trước|sau: $OUT"; exit 0
fi
ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf "$F" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a copy "$OUT"
echo "Đã chỉnh màu ($P, cường độ $K): $OUT"
