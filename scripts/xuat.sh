#!/usr/bin/env bash
# Xuất video từ dự án HyperFrames: render bản gốc chất lượng cao, nén bản đăng (crf 18), kiểm tra.
#   scripts/xuat.sh <du_an> <thu_muc_ra> <TenFile> [mốc giây để chụp kiểm tra ...]
# Ra: <thu_muc_ra>/_<TenFile>.mp4 (bản gốc rất nặng) và <thu_muc_ra>/<TenFile>.mp4 (bản đăng).
# Mỗi lần sửa nên xuất vào thư mục mới (ra6, ra7...) để không đè bản người dùng đã duyệt.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
du_an="$(cd "$1" && pwd)"; ra="$2"; ten="$3"; shift 3
mkdir -p "$ra"; ra="$(cd "$ra" && pwd)"
( cd "$du_an" && npx hyperframes render -o "$ra/_$ten.mp4" 2>&1 | grep -E "MB ·|rror" || true )
ffmpeg -nostdin -hide_banner -loglevel error -y -i "$ra/_$ten.mp4" -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -movflags +faststart "$ra/$ten.mp4"
"$here/kiem_tra.sh" "$ra/$ten.mp4" "$@"
