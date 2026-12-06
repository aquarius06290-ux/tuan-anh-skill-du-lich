# Tuấn Anh skill du lịch

Skill cho [Claude Code](https://claude.com/claude-code) giúp dựng **video du lịch từ footage thật của bạn** (drone, điện thoại, camera 360):
- **Reel / short dọc 9:16**, dài khoảng 30 giây, cho TikTok, Reels, Shorts.
- **Video dài 16:9** giữ trọn các cú bay flycam, kèm vài short cắt từ cùng bộ footage.

Có sẵn:
- **3 công thức reel**: (A) hook nói vào máy → tối về đen → reveal bằng drone; (B) lịch trình cắt nhanh theo nhạc; (C) vlog thử thách.
- **Cách dựng video dài + short đã được duyệt**, kèm bảng dựng mẫu.
- **Tiêu đề tên tỉnh** kiểu gương / kính / chrome, chữ lớn theo câu hát, thẻ địa điểm có ghim rơi và sóng lan, nhãn lịch trình.
- **Màu**: cân màu đồng đều giữa mọi cảnh rồi chỉnh màu núi rừng tươi (preset `tuoi` mặc định, thêm `nang`, `nhe`, `phimsang`, `dienanh`); cắt footage ngang thành dọc có khung lia bám người.
- **Phỏng vấn trước khi dựng**: hỏi câu hook, tiêu đề, câu chủ đề, cảm xúc chuyến đi; bạn tự viết hoặc chọn từ 3 phương án được đề xuất. Không có câu chữ mặc định.
- **Nhạc nền 3 cách**: đưa file của bạn; để Claude đề xuất 3 hướng nhạc, tìm và cắt đoạn nghe thử cho bạn chọn; hoặc xuất không nhạc để gắn nhạc của nền tảng khi đăng.
- **Cắt cảnh đúng nhịp bài hát**: đo phách và ô nhịp (`do_nhip.py`), mỗi cảnh mới hiện hẳn đúng phách mạnh đầu câu hát (`xep_canh.py` tính thời lượng), chữ lớn chạy ra đúng lúc hát câu chủ đề.
- **Nối nhạc liền mạch**: tìm chỗ bỏ/lặp đúng 4 ô nhịp hoặc nhảy vào điệp khúc (`tim_diem_noi.py`), ghép và in bảng dời mốc (`ghep_nhac.sh`).
- **Thêm clip điện thoại vào video flycam**: đổi HDR iPhone sang SDR (`hdr_sang_sdr.sh`), cân màu khớp drone, chèn như một cú cutaway đúng 4 ô nhịp.
- **Xuất và giao**: render + nén bản đăng + kiểm tra số hình/giây, đoạn đen, độ to (`xuat.sh`, `kiem_tra.sh`); chia phần dưới 30MB để gửi điện thoại khi cần (`gui_dien_thoai.sh`).
- **Bản điện ảnh nhẹ (khi bạn xin)**: giữ màu tươi + lớp ấm–xanh rất nhẹ, 30 hình/giây, không viền đen, mở/kết mờ chậm. Chế độ `"dien_anh": true` cũ (24 hình/giây, viền đen, màu phim) vẫn còn nhưng không dùng mặc định.
- **Kịch bản quay (shot list)** để gửi trước chuyến đi, kèm gợi ý điểm quay ở Cao Bằng.

> Skill chỉ dựng từ footage, nhạc và thông tin của chính bạn. Không tạo cảnh bằng AI để giả làm địa điểm thật, không dùng lại hình/nhạc/chữ của người khác, không bịa giờ hay chi phí.

## Cài đặt

```bash
git clone https://github.com/aquarius06290-ux/tuan-anh-skill-du-lich ~/.claude/skills/tuan-anh-skill-du-lich
```

Sau đó mở Claude Code và nói, ví dụ: *"Dựng video dài và 3 short từ footage flycam trong thư mục ~/Videos/caobang"*.

### Cần có trong máy
- `ffmpeg` / `ffprobe` (ví dụ `brew install ffmpeg`)
- `python3`
- Node.js để chạy `npx hyperframes` (engine dựng và xuất MP4). Nên cài thêm các skill HyperFrames cho Claude Code.
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) + numpy trong venv `~/.venvs/faster-whisper`: chép lời đoạn nói (`prep.sh --noi`), lấy mốc lời bài hát, chạy `do_nhip.py` và `tim_diem_noi.py`.

## Cấu trúc

| Đường dẫn | Việc |
|---|---|
| `SKILL.md` | Quy trình đầy đủ mà Claude làm theo |
| `scripts/prep.sh` | Soát footage: thông số, điểm cắt cảnh, bảng hình, chép lời |
| `scripts/can_mau.py` | Cân màu đồng đều giữa các cảnh, có thể cắt dọc |
| `scripts/grade.sh` | Chỉnh màu (preset `tuoi`, `nang`, `nhe`, `phimsang`, `dienanh`) |
| `scripts/hdr_sang_sdr.sh` | Đổi clip iPhone HDR sang SDR trước khi cân màu |
| `scripts/do_nhip.py` | Đo phách, ô nhịp, đầu câu của bài nhạc (cần numpy) |
| `scripts/tim_diem_noi.py` | Tìm chỗ nối nhạc liền mạch (bỏ/lặp N ô nhịp, nhảy vào điệp khúc) |
| `scripts/ghep_nhac.sh` | Ghép các đoạn nhạc bằng acrossfade, in bảng dời mốc |
| `scripts/xep_canh.py` | Tính thời lượng cảnh để mỗi cảnh vào đúng ô nhịp, báo cảnh thiếu nguồn |
| `scripts/xuat.sh`, `scripts/kiem_tra.sh` | Xuất bản gốc + bản đăng, kiểm tra fps, đoạn đen, độ to, khung tại mốc |
| `scripts/gui_dien_thoai.sh` | Chia video thành các phần < 30MB để gửi sang điện thoại |
| `scripts/cat_doc.sh` | Cắt footage ngang 16:9 thành dọc 9:16, khung lia bám người |
| `scripts/build.py` | Đọc `edl.json`, sinh `index.html` cho HyperFrames |
| `template/edl.mau.json` | Bảng dựng mẫu reel 30 giây (dạng A) |
| `template/edl.video-dai.json`, `template/edl.short.json` | Bảng dựng mẫu video dài 16:9 và short 9:16 đã được duyệt |
| `template/edl.dien-anh.json` | Bảng dựng mẫu short chế độ điện ảnh |
| `references/` | Phong cách reel du lịch, công thức dựng, kịch bản quay |

## Giấy phép
- Mã nguồn và tài liệu: [MIT](LICENSE).
- Font Be Vietnam Pro trong `template/fonts/`: © The Be Vietnam Pro Project Authors, giấy phép [SIL Open Font License 1.1](template/fonts/OFL.txt).
