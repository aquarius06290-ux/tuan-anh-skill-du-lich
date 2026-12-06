# Công thức dựng và cấu trúc edl.json

`edl.json` là bảng dựng: liệt kê cảnh theo thứ tự cùng chữ, ghim và nhạc. Chạy `scripts/build.py <du_an>` để sinh `index.html` (HyperFrames). Mẫu: `template/edl.mau.json` (reel dạng A), `template/edl.video-dai.json` và `template/edl.short.json` (bộ video dài + short đã được duyệt).

## Ba công thức reel 30 giây (lý do xem phong-cach-reel-du-lich.md)

### A. Hook nói → Reveal (mặc định, ăn view nhất)
| Khoảng | Việc |
|---|---|
| 0 → 5–8s | 1 shot nói vào máy, có tiếng (`"audio": true`, `"zoom": "none"`). Cắt lấy đoạn câu mạnh nhất, bỏ phần "ừm, à". |
| tại điểm nối | Shot đầu của reveal dùng `"trans_in": "dip"` (tối về đen 0,25s rồi sáng 0,5s). |
| +0,2s | `title` xuất hiện, giữ 3,5–4,5s. Kiểu `guong`, `kinh` hoặc `chrome`. |
| reveal | 5–9 shot drone hoặc cảnh rộng, mỗi shot 2–5s, `zoom: "none"` cho drone (máy đã tự chuyển động; cảnh tĩnh mới dùng `in`/`out`). Chủ yếu cắt thẳng; có thể `flash` 1 lần ở khoảnh khắc đỉnh. |
| 2–3s cuối | thẻ `location` (ghim rơi, sóng lan) trên shot toàn cảnh cuối. |
| nhạc | `music.start` = thời điểm hook kết thúc trừ 0,3s, `fade_in` 0,6s. |
| tổng | 26–30s |

### B. Lịch trình cắt nhanh
| Khoảng | Việc |
|---|---|
| 0–2s | POV xe máy hoặc cảnh rộng kèm `title` (hoặc nhãn lớn kiểu "TÊN ❤ CAO BẰNG 3N2Đ": dùng `days` với `style: "do"`, `y: 5`). |
| còn lại | Shot dài 0,4–0,7s, cắt đúng phách nhạc. Mỗi điểm 2–4 shot. |
| mỗi điểm | 1 `days` (`"vang"` hoặc `"do"`, 2 dòng: NGÀY / giờ – tên điểm) hoặc 1 `pins`. |
| chuyển ngày | 1 cú `whip` hoặc cảnh xoay 360 của camera. |
| kết | `"loop_frame": true` để vòng lặp liền. |
| tổng | 27–30s |

Lấy điểm phách nhạc: `~/.venvs/faster-whisper/bin/python3 -I scripts/do_nhip.py <nhac> --ra nhip.json`. Ghi `vao` (phách cảnh hiện) cho từng shot, mỗi shot 1 hoặc 2 phách, rồi `python3 scripts/xep_canh.py edl.json --bam nhip.json` để tính `dur`.

### C. Vlog thử thách
- Một shot dài có tiếng nói suốt.
- Chèn `markers` (số 1-2-3-4 đỏ) lên các đỉnh hoặc mốc.
- Thêm `notes` cho câu nói đắt (chữ trắng ngắn ở 72% chiều cao).
- Nhạc nhỏ (`volume` 0.25).

## Cấu trúc edl.json

```json
{
  "name": "Cao Bằng – Núi Mắt Thần",
  "format": "9:16",                 // 9:16 | 4:5 | 1:1 | 16:9
  "loop_frame": false,              // true: chèn 0,1s cuối lên đầu để vòng lặp liền
  "clips": [
    {"src": "assets/hook.mp4", "in": 2.0, "dur": 6.0, "audio": true, "zoom": "none"},
    {"src": "assets/drone1.mp4", "in": 0, "dur": 4.0, "trans_in": "dip", "zoom": "out", "focus": "50% 40%"},
    {"src": "assets/drone2.mp4", "in": 3, "dur": 3.0}
  ],
  "title": {"text": "CAO BẰNG", "style": "guong", "accent_words": [1], "at": 6.2, "dur": 4, "y": 30, "sub": ""},
  "pins":  [{"text": "Núi Mắt Thần", "at": 25, "dur": 3, "y": 16}],
  "days":  [{"text": "NGÀY 1", "text2": "8:45 – Núi Mắt Thần", "style": "do", "at": 3, "dur": 1.5, "y": 8}],
  "markers": [{"label": "1", "x": 0.45, "y": 0.40, "at": 2, "dur": 3}],
  "notes": [{"text": "Phải chờ 4 tháng mới có cảnh này", "at": 1, "dur": 2.5}],
  "music": {"src": "assets/nhac.mp3", "start": 5.7, "in": 0, "volume": 0.8, "fade_in": 0.6, "fade_out": 0.8}
}
```

Giải thích các trường:
- **`clips[].in`**: giây bắt đầu lấy trong file gốc.
- **`dur`**: thời lượng trên timeline. Tổng `dur` của tất cả clip là độ dài video.
- **`audio`**: `true` thì giữ tiếng gốc (chỉ dùng cho shot nói). Các shot khác bị tắt tiếng.
- **`zoom`**:
  - `in` (mặc định): đẩy chậm 1 → 1,08;
  - `out`: kéo 1,1 → 1;
  - `none`.
- **`trans_in`**: cách vào shot này. Gồm `cut` (mặc định), `dip`, `flash`, `whip`.
- **`focus`**: vị trí `object-position`, để căn lại khi footage ngang bị cắt thành dọc.
- **`rate`**: tốc độ phát, ví dụ 0.5 để quay chậm footage 60fps.
- **Ô `{{...}}`** trong mẫu: phải thay bằng chữ thật từ bước phỏng vấn; `build.py` dừng và báo nếu còn ô chưa điền.
- **`title.style`**:
  - `guong`: chữ trắng, các từ trong `accent_words` màu vàng nghệ, có bóng phản chiếu;
  - `kinh`: chữ rỗng viền trắng, bung dọc, có phản chiếu;
  - `chrome`: chữ bạc kim loại rất to, có dòng `sub` giãn chữ.
- **`days[].style`**: `vang` (viên vàng chữ đen) hoặc `do` (chữ đỏ viền trắng, in hoa).
- **`y`**: vị trí theo % chiều cao khung, tính từ trên xuống.

## Trường cho chế độ điện ảnh

```json
"dien_anh": true,                  // 24 hình/giây, không zoom, chữ kiểu phim, viền đen nếu khung ngang
"fps": 24,                         // tuỳ chọn, ghi đè số hình/giây
"letterbox": 2.39,                 // tỉ lệ màn ảnh rộng; 0 = tắt
"title": {"text": "...", "sub": "...", "style": "phim"},
"music": {"src": "...", "lang": [[17.3, 18.5]]},   // khoảng lặng: nhạc lắng từ 17,3s, bùng lại đúng 18,5s
"am_thanh": [
  {"src": "assets/am_suoi.m4a", "at": 0, "dur": 35.8, "volume": 0.35, "fade_in": 1.5, "fade_out": 2.0},
  {"src": "assets/am_vut.mp3", "at": 15.9, "dur": 5.5, "volume": 0.3, "fade_in": 0}
]
```

- `style: "phim"` dùng được cho `title`, `bigtexts`, `location`, kể cả khi không bật `dien_anh`.
- `am_thanh[].at/dur` tính theo giây trên video; `in` là giây bắt đầu lấy trong file.
- Tổng thời lượng mỗi khối không được vượt độ dài video (hyperframes check sẽ báo).

## Quy tắc chữ

- Chữ chỉ đặt ở dải 5–40% chiều cao. Không đè lên mặt người.
- Mỗi lúc chỉ có 1 lớp chữ chính.
- Tiêu đề tối đa 2–3 từ, ví dụ "CAO BẰNG", "BẢN GIỐC". Có dấu hay không dấu thì hỏi người dùng.
- Font Be Vietnam Pro, có sẵn trong `template/fonts` và đủ dấu tiếng Việt.

## Quy trình kiểm tra

1. `npx hyperframes check`: phải ra 0 lỗi. 4 cảnh báo `nested_structure_needs_subcomposition` là bình thường, không ảnh hưởng bản xuất.
2. `npx hyperframes snapshot --at <mốc>`: xem các mốc chuyển, tiêu đề, ghim, nhãn.
3. Cho người dùng xem bảng hình, sau đó mới xuất: `scripts/xuat.sh <du_an> <thư_mục_ra> <TenFile> <mốc chữ…>`.
4. Đọc kết quả `kiem_tra.sh` trong lúc xuất: số hình/giây, có tiếng, thời lượng, đoạn đen giữa video, độ to.

## Chữ lớn kiểu tiêu đề và thẻ địa điểm có hiệu ứng (người dùng ưa dùng hơn chữ phụ và ghim đơn giản)

```json
"bigtexts": [{"text": "{{CAU_CHU_DE}}", "accent_words": [-1], "at": 17.6, "dur": 3.6, "y": 18, "size": 140}],
"location": {"name": "{{TEN_DIEM}}", "accent_words": [-1], "sub": "{{HUYEN · TINH}}",
             "at": 27.5, "dur": 8.9, "y": 18, "size": 130, "fade_out": false}
```

- `bigtexts` dùng cho câu chủ đề hoặc câu nhấn, lấy từ bước phỏng vấn (người dùng viết hoặc chọn từ 3 phương án em đề xuất).
  - Chữ trắng, các từ trong `accent_words` màu vàng (đánh số từ 0 tính trên toàn câu; số âm đếm từ cuối, `-1` là từ cuối). Từng chữ cái hiện dần, dòng cuối có bóng phản chiếu, nhìn giống tiêu đề mở đầu.
  - Dấu `|` để xuống dòng. Khổ dọc nên chia 2 dòng, khổ ngang để 1 dòng.
  - Chữ chạy ra đúng lúc ca sĩ bắt đầu hát câu đó (người dùng chê cả sớm lẫn trễ; bản duyệt đặt đúng mốc người dùng nghe được). Không có lời thì đặt đúng lúc nhạc bùng.
- `location` là thẻ kết thúc.
  - Ghim đỏ rơi xuống nảy nhẹ, 3 vòng sóng lan ra, vạch sáng trắng-vàng kéo ngang, tên điểm hiện từng chữ cái, dòng `sub` trượt lên, ghim nhấp nhô.
  - Dùng ở cuối video dài và MỌI short, thay cho `pins` dạng chữ phụ (người dùng thấy dạng cũ nhàm).
  - Đặt `y` lên vùng trời hoặc núi để thẻ không đè cầu hay người.
  - Với video có `fade_to_black`, đặt `fade_out: false` để thẻ mờ cùng hình.
- Không dùng chữ phụ kiểu "Cả nhà mình đi …" ở đầu short nếu người dùng không yêu cầu.
