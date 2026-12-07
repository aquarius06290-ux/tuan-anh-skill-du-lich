---
name: tuan-anh-skill-du-lich
description: Tuấn Anh skill du lịch — quy trình trọn gói dựng video du lịch từ footage thật (drone, điện thoại, camera 360) thành reel/short dọc 9:16 khoảng 30 giây và video dài 16:9, xuất MP4 bằng HyperFrames: soát footage, đổi HDR iPhone, cân màu đồng đều, đo nhịp bài hát và cắt cảnh đúng phách mạnh đầu câu, nối/cắt nhạc liền mạch, chữ chạy đúng câu hát, xuất và kiểm tra, giao bản dài (chia phần gửi điện thoại khi được yêu cầu). Có 3 công thức reel (hook nói → reveal bằng drone, lịch trình cắt nhanh theo nhạc, vlog thử thách), cân màu đồng đều mọi cảnh, tiêu đề tên tỉnh kiểu gương/kính/chrome, chữ lớn theo câu hát, thẻ địa điểm có ghim rơi và sóng lan, cắt footage ngang thành dọc bám người, phỏng vấn người dùng để lấy câu hook, tiêu đề, câu chủ đề (hoặc đề xuất 3 phương án), chọn nhạc nền (người dùng đưa file hoặc đề xuất và tìm giúp), và kịch bản quay trước chuyến đi. Dùng khi người dùng đưa footage du lịch và muốn làm reel/TikTok/Shorts hay video dài về một điểm đến (nhất là Cao Bằng, vùng núi phía Bắc); khi nói "dựng video du lịch", "dựng reel Cao Bằng", "video lịch trình 3N2Đ", "làm video dài và mấy short từ footage flycam"; hoặc khi cần shot list trước khi đi quay.
---

# Tuấn Anh skill du lịch

Skill này dựng video từ **footage thật của người dùng**:
- Chọn đoạn từ footage, cắt, cân màu và chỉnh màu.
- Thêm tiêu đề, chữ lớn theo nhạc, thẻ địa điểm, nhãn lịch trình, nhạc.
- Xuất MP4 bằng HyperFrames: reel/short dọc 9:16 và video dài 16:9 từ cùng một bộ footage.

Skill không tạo cảnh bằng AI để giả làm địa điểm thật.

Tài liệu đi kèm:
- `references/phong-cach-reel-du-lich.md`: những gì làm nên một reel du lịch dễ lan truyền (số đo và nhận định), đọc khi cần lý do cho một lựa chọn.
- `references/cong-thuc-dung.md`: 3 công thức dựng và cấu trúc `edl.json`. **Đọc trước khi dựng.**
- `references/kich-ban-quay.md`: shot list và gợi ý điểm quay Cao Bằng. Gửi cho người dùng khi họ chưa đi quay.
- `template/`: `edl.mau.json` (reel dạng A), `edl.video-dai.json` và `edl.short.json` (bộ video dài + short đã được duyệt).

## Quy trình từ đầu đến cuối

`PY=~/.venvs/faster-whisper/bin/python3` (Python có numpy + faster-whisper; python3 hệ thống không có numpy). `S=<thư mục skill>/scripts`.

**A. Chuẩn bị**
1. **Phỏng vấn ngắn** một lượt (mục "Phỏng vấn"). Chữ trên video (tiêu đề, câu hook, câu chủ đề, tên điểm) lấy từ câu trả lời của người dùng, **không có câu mặc định**.
2. **Chọn nhạc** (mục "Nhạc nền"): người dùng đưa file, hoặc em đề xuất và tìm giúp.
3. **Tạo dự án** `~/Videos/reel-du-lich/<ten-du-an>/`. `build.py` đọc một `edl.json` mỗi thư mục, nên **mỗi video là một thư mục con** có `assets/` riêng: `dai/` cho video dài, `short1/`, `short2/`… cho từng short (cảnh dùng chung thì tạo liên kết cứng `ln`). Tên file không dấu. Footage gốc để nguyên chỗ cũ, không sửa, không xóa.

**B. Footage**
4. **Soát footage**: `$S/prep.sh <thư_mục_footage_gốc> --noi` → đọc `_soat/tong_hop.txt`, xem bảng hình `_soat/*.jpg`, đọc `*.loi.txt` nếu có đoạn nói. Ghi lại từng clip: nội dung từng đoạn (giây), hướng máy (bay tới, lùi, xoay quanh, lia trái→phải), có người không. Ưu tiên shot người nhỏ trong cảnh rộng, drone kéo lùi, bay qua vòm.
5. **Clip điện thoại iPhone** (HDR) thì đổi sang SDR trước: `$S/hdr_sang_sdr.sh IMG.MOV moi/IMG_sdr.mp4`.
6. **Cân màu rồi chỉnh màu** (mục "Màu đồng đều cho mọi cảnh"): `python3 -I $S/can_mau.py <nguon> _tam/X.mp4 --in <giây> --dur <giây>` rồi `$S/grade.sh _tam/X.mp4 assets/X.mp4 tuoi 0.75` cho MỌI cảnh cùng preset.
   - Xem thử trước: `PREVIEW=1 $S/grade.sh vao.mp4 xem.jpg tuoi 0.8`, cho người dùng xem trước/sau.
   - Preset: `tuoi` (núi, ruộng, trời xanh – mặc định, người dùng thích), `nang` (hoàng hôn), `nhe` (cảnh đẹp sẵn). Cường độ 0.6–0.9; cảnh cận người 0.55.
   - Cắt đoạn dài hơn dự tính 1–2 giây để sau này còn chỗ khớp phách.
   - Khổ dọc 9:16 từ footage ngang: `can_mau.py --khung 9:16 --tam ...` hoặc `cat_doc.sh` (mục "Footage ngang → dọc").

**C. Nhạc**
7. **Mốc lời**: chép lời có mốc từng chữ:
   `$PY -c "from faster_whisper import WhisperModel as W; m=W('small',device='cpu',compute_type='int8'); s,_=m.transcribe('nhac.wav',language='vi',word_timestamps=True); [print(f'{x.start:7.2f} {x.text}') for x in s]"`
   (đổi nhạc sang wav 16 kHz mono trước; đoạn dạo đàn dài có thể làm whisper bịa chữ, chép từng đoạn 30–60 giây nếu cần). Lấy mốc đầu các câu: vào lời, điệp khúc, câu chủ đề. Mốc ở điệp khúc lặp lại có thể lệch 0,5–1 giây.
8. **Đo nhịp**: `$PY -I $S/do_nhip.py nhac.m4a --moc <đầu câu 1>,<đầu câu 2>,<đầu câu 3> --ra <du_an>/nhip.json` → chu kỳ phách, các ô nhịp (phách mạnh), đầu câu.
9. **Cho nhạc vừa video** (nếu cần): tìm chỗ nối bằng `$PY -I $S/tim_diem_noi.py bai.mp3 --tu A --den B --o-nhip 4` (bỏ/lặp 4 ô nhịp trong đoạn dạo đàn) hoặc `--toi Y` (nhảy vào điệp khúc). Điểm ≥ 0,65 là liền. Ghép bằng `$S/ghep_nhac.sh bai.mp3 assets/nhac.m4a "0:X+0.1,Y-0.1:..." 3.1`; script in bảng dời mốc gốc → mốc nền để dời mốc lời theo. Sau khi ghép, chạy lại bước 8 trên file nhạc nền.

**D. Dựng**
10. **Kịch bản cắt**: chia bài thành các câu (8 ô nhịp), mỗi câu một cảnh chủ đạo hợp lời (mục "Cắt cảnh bám nhịp"). Viết `edl.json` từ mẫu trong `template/`, mỗi clip ghi `"vao"` (giây cảnh hiện hẳn = ô nhịp đầu câu) và `"fade"`, gốc edl ghi `"het"`. Thay mọi ô `{{...}}` bằng chữ đã chốt.
11. **Tính thời lượng**: `python3 $S/xep_canh.py <du_an>/edl.json --bam <du_an>/nhip.json` → bám ô nhịp, tính `dur`, báo cảnh nào thiếu nguồn (thì cân màu lại đoạn dài hơn bằng `can_mau.py --theo <đoạn cũ>` để màu không đổi).
12. **Chữ**: tiêu đề ở 2–8 giây; chữ lớn `bigtexts.at` = đúng lúc ca sĩ bắt đầu hát câu chủ đề; thẻ `location` trên toàn cảnh cuối, đặt ở một ô nhịp.
13. **Dựng và kiểm**: `python3 $S/build.py <du_an>` → `npx hyperframes check` (0 lỗi) → `npx hyperframes snapshot --at <mọi điểm cắt, chữ lớn, thẻ địa điểm>` và xem bảng hình: chữ đủ dấu, không che mặt, người không bị cắt, không có khung đen.

**E. Xuất và giao**
14. **Xuất**: `$S/xuat.sh <du_an> <thư_mục_ra> <TenFile> <mốc chữ lớn…>` → bản gốc `_TenFile.mp4` + bản đăng `TenFile.mp4` (crf 18) + kiểm tra số hình/giây, đoạn đen, độ to, khung tại các mốc. Mỗi lần sửa xuất thư mục mới (`ra6`, `ra7`…), không đè bản đã duyệt.
15. **Giao**: báo đường dẫn **bản dài đầy đủ**, mốc phút:giây của chữ lớn và cảnh chèn (để người dùng nghe lại), và điều gì chưa kiểm được. **Chỉ khi người dùng bảo "gửi sang thiết bị/điện thoại"** mới chạy `$S/gui_dien_thoai.sh <thư_mục_ra>/_TenFile.mp4 <thư_mục_ra>/gui_dt TenNgan` (các phần < 30MB) rồi gửi, ghi rõ tên bản (ra7…) để không xem nhầm.
16. **Sửa theo góp ý**: sửa đúng điểm được nêu, giữ mọi thứ đã duyệt; ghi bài học vào skill này. Dọn bản cũ chỉ khi người dùng bảo, chuyển vào Thùng rác và hỏi trước nếu trong đó có thứ không có ở bản mới (ví dụ các short).
17. **Gợi ý caption**: dòng 1 📍Tỉnh – Tên điểm; dòng 2 link Google Maps (người dùng tự lấy); lịch trình, chi phí chỉ theo số người dùng đưa; cuối là hashtag tên tỉnh.

**Footage ngang → dọc** (reel/short):
- Chụp các khung có vạch 10% ở đầu, giữa và cuối mỗi đoạn để đo tâm người: `ffmpeg -ss <giây> -i in.mp4 -frames:v 1 -vf "scale=960:-2,drawgrid=w=iw/10:h=ih:t=1:c=yellow@0.6" khung.jpg`.
- `$S/cat_doc.sh vao.mp4 ra.mp4 in dài c0 c1 [t_giữa c_giữa]`, hoặc `can_mau.py --khung 9:16 --tam "0:.78,2:.58,..."` cho nhiều mốc.
- Soát lại bằng dải 2 khung/giây; drone vừa bay vừa xoay nên người có thể trôi ra mép.

Reel 30 giây theo công thức A/B/C: xem `references/cong-thuc-dung.md`. Reel dạng B lấy phách bằng `do_nhip.py` rồi cắt theo phách.

## Phỏng vấn (bước 1)

Hỏi gọn trong **một tin nhắn**, đánh số để người dùng trả lời nhanh; câu nào họ bỏ qua thì em đề xuất ở bước sau.

1. **Footage** ở thư mục nào? Có đoạn nào nói vào máy không?
2. **Làm gì**: reel 30 giây, hay video dài kèm vài short? (Mặc định: footage drone dài → video dài + short; có đoạn nói vào máy → reel A; nhiều điểm → reel B.)
3. **Địa điểm**: tên điểm, xã/huyện, tỉnh, viết chính xác. Tiêu đề muốn có dấu hay không dấu?
4. **Câu hook / câu mở đầu**: đã có câu muốn nói hoặc hiện chữ chưa? Nếu footage có đoạn nói, em chép lời (`prep.sh --noi`) rồi chọn câu mạnh nhất.
5. **Cảm xúc chính** của chuyến đi: gia đình sum vầy, chinh phục, bình yên, hùng vĩ, tuổi thơ, tình yêu quê hương…? Có điều gì đặc biệt về nơi này muốn người xem biết (cảnh, mùa, câu chuyện)?
6. **Câu chủ đề** (chữ lớn giữa video): tự viết, hay để em đề xuất?
7. **Lịch trình, giờ, chi phí** (chỉ khi làm reel lịch trình hoặc cần caption): chỉ dùng số người dùng đưa.
8. **Nhạc**: có file riêng không? (xem mục "Nhạc nền".)

**Khi người dùng để em đề xuất chữ:**
- Viết **3 phương án** cho mỗi chỗ cần chữ (tiêu đề, câu hook, câu chủ đề), dựa đúng vào địa điểm, cảm xúc và câu chuyện họ kể; nếu đã chép lời đoạn nói thì ưu tiên câu của chính họ.
- Tiêu đề tối đa 2–3 từ (thường là tên tỉnh hoặc tên điểm); câu chủ đề 3–6 từ, chia 2 dòng ở khổ dọc.
- Không chép khẩu hiệu, lời bài hát hay câu của kênh khác. Lời bài hát chỉ dùng khi bài đó là nhạc người dùng có quyền dùng và họ muốn hiện câu đó.
- Gửi các phương án dạng danh sách để người dùng chọn hoặc sửa, rồi mới viết vào `edl.json`.
- Tên địa điểm không chắc cách viết thì hỏi lại, không tự sửa.

## Nhạc nền (bước 2)

Đưa người dùng 3 lựa chọn:

**A. Người dùng có file nhạc** (bài của họ hoặc bài đã có quyền dùng): chép vào `assets/`, đặt tên không dấu, rồi làm theo mục "Nhạc của người dùng" bên dưới (tìm đoạn bùng, mốc lời, cắt cho vừa độ dài).

**B. Em đề xuất và tìm giúp:**
1. Từ địa điểm, cảm xúc và kiểu video, đề xuất **3 hướng nhạc** bằng lời, mỗi hướng một dòng: tâm trạng, nhịp (BPM), nhạc cụ, vì sao hợp. Ví dụ: "điện ảnh hùng tráng, 90 BPM, dây + trống lớn, hợp drone kéo lùi qua núi".
2. Người dùng chọn một hướng (hoặc cả 3 để nghe thử). Hỏi trước khi tải nhạc về.
3. Tìm nhạc bằng `media-use`, mỗi hướng một lệnh:
   `npx hyperframes media-use resolve --type bgm --intent "<hướng nhạc, tiếng Anh>" --project <du_an>`
   - Thư viện nhạc này cần đăng nhập `heygen`. Chạy `npx hyperframes media-use resolve --doctor` trước; nếu chưa đăng nhập, hỏi người dùng muốn đăng nhập hay tạo nhạc trên máy (xem `media-use` → `audio/references/bgm.md`), không tự chọn.
   - Ghi lại nguồn của từng bài (tên, thư viện) để người dùng biết bài lấy ở đâu.
4. Cắt mỗi bài một đoạn nghe thử 15–20 giây quanh chỗ nhạc bùng, gửi người dùng nghe rồi chọn.
5. Bài đã chọn xử lý như phương án A.

**C. Dùng nhạc có sẵn của nền tảng khi đăng** (TikTok, Facebook, YouTube): xuất video không nhạc (bỏ khối `music` trong `edl.json`), giữ chỗ cho cú chuyển và chữ lớn rơi đúng nhịp dự kiến, để người dùng tự gắn bài thịnh hành của nền tảng khi đăng. Hợp khi người dùng muốn dùng một bài hát nổi tiếng: nhúng thẳng vào video dễ bị tắt tiếng hoặc chặn vì bản quyền.

Không lấy nhạc từ video của người khác.

## Bản điện ảnh (chỉ khi người dùng xin)

**Chỉ bật khi người dùng yêu cầu rõ kiểu phim.** Mặc định luôn là phong cách tươi: màu rực, chữ đậm trắng-vàng có phản chiếu, thẻ địa điểm ghim rơi và sóng lan, không lót tiếng nền. Khi dựng thử chế độ này trên footage Cầu Bản Mom, người dùng thấy không ưng bằng bản tươi: màu tối và nhạt, chữ mảnh khó đọc, thẻ địa điểm nhạt, tiếng nền và khoảng lặng thừa. Vì vậy không tự đề xuất nó làm mặc định. Nếu người dùng muốn thử, nên làm cả hai bản từ cùng footage để họ so sánh.

**Cách làm bản điện ảnh sau góp ý (dùng mặc định khi người dùng xin bản điện ảnh):**
- **Không bật `"dien_anh": true`** cho video có người. Người dùng chê 24 hình/giây bị giật, và viền đen 2.39 cắt ngang người trong cảnh gia đình. Giữ 30 hình/giây, khung 16:9 đầy đủ, không viền đen.
- Màu giữ như bản tươi đã duyệt (`grade.sh ... tuoi`). Người dùng thấy `phimsang` vẫn hơi u tối. Chỉ được phủ thêm một lớp ấm–xanh rất nhẹ, không giảm độ sáng, không viền tối, không hạt:
  `colorbalance=rs=-0.03:gs=0.005:bs=0.035:rh=0.035:gh=0.01:bh=-0.03,selectivecolor=greens=-0.08 0 0.04 0`. Đo YAVG/SATAVG phải không thấp hơn bản tươi. Cách chạy một lượt: `EXTRA="<chuỗi lọc trên>" grade.sh vao.mp4 ra.mp4 tuoi 0.75` (biến EXTRA phủ thêm sau preset; trong vòng lặp `while read` nhớ thêm `</dev/null` để ffmpeg không ăn mất dòng kế tiếp).
- Giữ nguyên chữ đã duyệt: tiêu đề `guong`, chữ lớn và thẻ địa điểm `dong`, vị trí như bản tươi.
- Không lót tiếng nền, không chèn khoảng lặng.
- Chất phim còn lại là mở đầu mờ từ đen 2 giây, kết thúc mờ về đen 3 giây; điểm cắt và độ dài hòa hình theo mục "Cắt cảnh bám nhịp" như bản tươi.

**Tính năng điện ảnh cũ còn trong `build.py`** (người dùng đã chê; chỉ dùng khi họ đòi rõ từng thứ). Khi bật `"dien_anh": true` sẽ có:
- 24 hình/giây (đổi bằng `"fps"`), viền đen 2.39:1 (`"letterbox": 0` để tắt), không zoom tự động, chữ kiểu `phim` (chữ giãn rộng, hiện mờ chậm, không phản chiếu).
- Đi kèm có thể dùng: `grade.sh ... dienanh 0.9` (màu phim bạc), âm thanh nền `am_thanh` (tiếng suối, gió lấy từ `media-use`, nhỏ hơn nhạc 10–15 dB), khoảng lặng `music.lang` trước cú bùng.

Mẹo dựng chất phim vẫn dùng được với bản tươi:
- Kể 3 nhịp **đi – đến – ngắm**: mở bằng cảnh cận hoặc toàn cảnh, kết bằng shot dài, chậm, kéo ra xa.
- Nối cảnh theo hướng chuyển động: cảnh trước đi sang phải thì cảnh sau cũng chuyển động sang phải.
- Chữ lớn đặt trên vùng tối, đồng màu (núi xanh, mặt nước); tránh vách đá sáng hay trời trắng.

Mẫu: `template/edl.dien-anh.json`.

## Cách dựng đã được duyệt: video dài + nhiều short từ cùng footage

Đây là cách đã cho ra bộ video người dùng ưng ý (footage drone gia đình ở Cầu Bản Mom, Trùng Khánh, Cao Bằng, 12/2026). Bản dài chốt cuối là bản dựng lại cắt theo phách (ra7): 9 cảnh, 2:38, có 1 cảnh chèn quay bằng điện thoại. Làm theo cách này khi có footage drone dài và một bài nhạc riêng. Bảng dựng mẫu: `template/edl.video-dai.json`, `template/edl.short.json`.

**Màu đồng đều cho mọi cảnh (bắt buộc):**
- Chạy `scripts/can_mau.py` cho từng đoạn trước, để kéo vùng tối/sáng, cân bằng trắng và độ bão hòa về một chuẩn.
- Sau đó chạy `grade.sh` với CÙNG một preset và CÙNG cường độ cho mọi đoạn, kể cả các short.
- Không đổi preset theo từng cảnh, vì người xem sẽ thấy màu chỗ đậm chỗ nhạt và mất mạch cảm xúc.
- Đoạn dài có ánh sáng thay đổi thì tách làm 2, cân riêng từng phần, rồi nối bằng `fade` trùng khung để màu chuyển mượt.

**Thêm footage điện thoại hoặc máy ảnh vào video flycam:**
- Clip iPhone thường quay HDR (HLG/Dolby Vision, `color_transfer=arib-std-b67`). Nếu đưa thẳng vào thì màu bị bạc và nhạt. Trước khi cân màu, chuyển sang SDR bằng VideoToolbox (ffmpeg trên máy không có zscale):
  `scripts/hdr_sang_sdr.sh in.MOV out_sdr.mp4` (tự nhận HLG/PQ; dùng `format=p010le`, `nv12` sẽ lỗi).
- Footage nắng gắt quay bằng máy ảnh hoặc điện thoại thường đậm màu gấp đôi drone. `can_mau.py` tự giảm độ đậm (k tối thiểu 0,6) khi SAT vượt 1,4 lần mức chuẩn.
- Cảnh nhiều nước xanh ngọc hoặc nhiều cây lá sẽ làm số đo U lệch, nhưng đó là màu cảnh chứ không phải sai cân bằng trắng. Khi đó dùng `du`/`dv` của một đoạn khác trong cùng clip (cùng lúc, cùng ánh sáng), đừng để script kéo về chuẩn.
- Clip đi bộ cầm tay có máy lia qua lại: cắt dọc bằng `can_mau.py --khung 9:16 --tam "0:.78,2:.58,4:.25,...,16:.60"`, tức nhiều mốc `giây:tâm` đọc từ bảng hình 1 khung/giây có lưới 10%, để con đường hoặc người luôn ở giữa khung. Cảnh nhiều nước hoặc lá cây thì thêm `--theo <giây>,<thời_lượng>` để lấy số đo màu từ một đoạn khác cùng clip.
- Muốn chèn thêm cảnh vào video dài đã duyệt, kéo dài nhạc bằng một đoạn có cấu trúc giống chỗ nối cũ, ví dụ nhảy vào điệp khúc sớm hơn. Sau đó dời mọi cảnh, chữ và thẻ phía sau đúng bằng độ dài đoạn nhạc thêm vào, để các khoảnh khắc đã khớp nhạc vẫn giữ nguyên.
- **Chỉ lấy 1 cảnh đẹp nhất**, không xếp 2 cảnh cùng hướng lia máy (ví dụ 2 cảnh đều lia trái sang phải). Người dùng thấy lặp và thừa. Đoạn chèn nên dài khoảng 8–9 giây.
- **Nhường chỗ trong nhạc:** tìm đoạn dạo đàn lặp lại và cắt bớt đúng 4 nhịp. Dò bằng `scripts/tim_diem_noi.py` (so khớp spectral flux trước và sau điểm cắt, ≥0,65 là liền). Như vậy lời hát hợp cảnh vẫn rơi đúng cảnh chèn, rồi dời mọi chữ và cảnh sau đó lùi đúng số giây đã cắt.

**Cắt cảnh bám nhịp (cách đạo diễn, người dùng yêu cầu):**
- Đo nhịp bài hát trước khi dựng bằng `scripts/do_nhip.py` (onset spectral flux, dò phách bằng quy hoạch động). Bài "Cứ đi rồi sẽ đến" có phách khoảng 0.505 giây, ô nhịp khoảng 2.02 giây.
- Tìm phách mạnh của câu: lấy mốc lời hát (whisper) và chọn phách gần nhất. Các đầu câu cách nhau đúng 32 phách (8 ô nhịp) là đúng pha.
- Mỗi cảnh mới phải **vào hẳn đúng phách mạnh đầu câu hát**: `start = phach − fade`, và cảnh trước kết thúc đúng phách đó (`scripts/xep_canh.py` tính sẵn). Đoạn nhạc nhẹ hòa hình 2 phách (1.0 giây). Vào điệp khúc hoặc cảnh chèn thì hòa 1 phách (0.5 giây) cho dứt khoát.
- Một cú máy flycam liền thì để liền, không cắt đôi rồi ghép lại cùng một cảnh (đừng làm L01+L02).
- Cảnh chèn đặt như **cutaway** giữa một cú máy dài: cú máy trước dừng, chèn 4 ô nhịp, rồi quay lại đúng chỗ cú máy đang bay tiếp. Không để cùng một khung cảnh (ví dụ cầu dẫn vào bản sương) xuất hiện hai lần quanh cảnh chèn.
- Khi kéo dài cảnh để khớp phách, cân màu lại bằng `can_mau.py --theo <đoạn cũ>` để số đo màu trùng bản đã duyệt.

**Video dài:**
- Footage drone thì giữ khổ 16:9 (`"format": "16:9"`) để không mất toàn cảnh.
- Giữ trọn các cú bay vào, bay ra. Shot 12–40 giây là bình thường. `zoom: "none"` cho footage drone (máy đã tự chuyển động).
- Nối cảnh bằng `"trans_in": "fade"`, điểm cắt đặt theo mục "Cắt cảnh bám nhịp" ở trên. Mở bằng `fade_from_black` 1,5 giây, kết bằng `fade_to_black` 2,5 giây.
- Tiêu đề tên tỉnh kiểu `guong`, `size` khoảng 170px, dòng `sub` ghi tên điểm · huyện.
- Chữ lớn (`bigtexts`) là câu chủ đề đã chốt ở bước phỏng vấn; có thể lặp lại ở điệp khúc cuối.
- **Chữ phải chạy ra cùng lúc ca sĩ bắt đầu hát câu đó** (`at` = mốc tiếng hát đầu câu), không trễ, không sớm. Mốc whisper ở điệp khúc lặp lại có thể lệch 0,5–1 giây. Vì vậy, sau khi xuất, báo cho người dùng mốc phút:giây của từng chữ lớn để họ nghe lại; họ chỉnh thì đặt đúng mốc họ đưa. Ví dụ ở bản Cầu Bản Mom đã duyệt: "CỨ ĐI RỒI SẼ ĐẾN" đặt ở 1:05 và 2:03 (bản trước để 1:06,2 và 2:02,1 bị chê lệch).
- Kết bằng thẻ `location` (ghim rơi, sóng lan) trên shot toàn cảnh cuối, `fade_out: false` để thẻ mờ cùng hình.

**Nhạc của người dùng:**
1. Đo độ to theo 0,1 giây để tìm các đoạn trong bài (đoạn dạo, lời, điệp khúc bùng): `ffmpeg -i nhac.m4a -af "astats=metadata=1:reset=4410,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-" -ar 44100 -f null -`.
2. Chạy faster-whisper với `word_timestamps` để lấy mốc lời (điệp khúc, câu chủ đề).
3. Nếu bài dài hơn video, ghép 2 đoạn có cấu trúc giống nhau (ví dụ hết đoạn không lời 1 nối vào điệp khúc cuối) bằng `acrossfade` 0,2 giây, tránh cắt ngay đầu câu hát.
4. Đặt khoảnh khắc mạnh nhất (cả nhà reo, flycam vút lên) đúng lúc nhạc bùng hoặc đúng câu chủ đề.
5. File mp3 có ảnh bìa thì phải thêm `-vn` khi xử lý bằng ffmpeg.
6. Nhạc đã cắt sẵn đúng độ dài thì đặt `volume` 1.0, `fade_in`/`fade_out` 0,05 giây (độ mờ để phần hình lo).

**Short:**
- Mỗi short lấy một đoạn nhạc 30–36 giây quanh điệp khúc hoặc đoạn bùng; khổ 9:16, cắt dọc bằng `cat_doc.sh`/`can_mau.py --khung 9:16`.
- Mỗi short chỉ 2–4 shot dài, điểm cắt bám ô nhịp như video dài (ghi `vao`/`het`, chạy `xep_canh.py`), hòa hình 1–2 phách, kết bằng `fade_to_black` 1,5 giây.
- Mỗi short chọn một chủ đề, ví dụ:
  - gia đình và flycam bay xa;
  - toàn cảnh;
  - cả nhà đi trên cầu.
- Chữ lớn 2 dòng (`|`) chạy ra đúng lúc ca sĩ bắt đầu hát câu chủ đề (hoặc đúng lúc nhạc bùng nếu không có lời), không sớm, không trễ.
- MỌI short đều kết bằng thẻ `location`, không dùng ghim chữ nhỏ `pins` (trông nhàm).
- **Khung đầu làm ảnh bìa** (người dùng chọn): chữ móc đầu short đặt `"at": 0` và `"hien_ngay": true` (dùng cho `title` hoặc `bigtexts`) để chữ hiện đủ ngay khung số 0, không chạy chữ vào. Cảnh đầu phải có người trọn trong khung. Ảnh bìa xuất kèm = khung 0 (`ffmpeg -i _Short.mp4 -frames:v 1 -q:v 2 bia.jpg`).
- Short viral: 28–30 giây, mỗi short một đoạn nhạc khác nhau, chữ móc ngay giây đầu (câu hỏi gợi tò mò như "CÂY CẦU NÀY Ở ĐÂU VẬY?" rồi thẻ địa điểm cuối video trả lời), cảnh cuối nối được về cảnh đầu khi phát lặp.
- Không thêm chữ phụ kiểu "Cả nhà mình đi …" ở đầu short nếu người dùng không yêu cầu.

**Chữ khóa và lóe sáng (học từ video mẫu anh gửi, dùng ở phim "Nhà Mình" 12/2026):**
- `edl.json` → `"chukhoa": [{"text","sub","at","dur","size","y","icon"}]`: icon ngôi nhà–trái tim, 2–4 chữ lớn font Avenir Next Condensed (máy Mac có sẵn, đủ dấu tiếng Việt) gõ ra từng ký tự, dòng nhỏ hiện dần từng chữ. Mỗi chữ khóa đặt ở một đầu câu nhạc (ô nhịp); đổi chữ mà không cần cắt hình, hợp footage drone chậm.
- `"trans_in": "leak"`: hòa hình kèm vệt sáng cam lướt qua. Chỉ dùng 1–2 lần ở chỗ đắt nhất (vào điệp khúc, cảnh kết).
- Chữ khóa là chữ tự viết theo câu chuyện, không chép lời bài hát.
- Bài dài thì ưu tiên dùng liền từ đầu bài tới hết điệp khúc 1 và kết ở khoảng lặng tự nhiên sau điệp khúc, khỏi cắt nối nhạc.

- Chữ nghệ thuật (anh chê chữ khóa trơn là đơn điệu): `chu_b` tiêu đề kiểu bìa tạp chí (Didot nghiêng, dòng ngày quay, hai vạch mảnh), `chu_a` dòng viết tay Snell Roundhand vắt lên chữ in lớn có ánh vàng, `chu_c` chữ khổng lồ nằm sau núi (cần lớp núi tách sẵn `.webm` có kênh trong suốt, làm bằng dò sống núi từng khung), `dia_diem_didot` thẻ địa điểm cùng tông. Font phải khai @font-face local() nếu không `check` báo lỗi.
- Anh thấy bản RnB chill + lớp ấm–xanh + hòa hình dài + kết mờ đen là "buồn". Cách sửa đã duyệt: mở bằng bản chill rồi bùng sang bản gốc sôi động cùng tông, cùng tốc độ đúng đầu điệp khúc; màu tươi không lớp ấm–xanh; sau chỗ bùng thì cắt dứt khoát theo ô nhịp; kết nhanh.

## Hàng rào

- Không bịa giờ, chi phí, tên điểm trong nhãn hay caption. Chỉ dùng thông tin người dùng đưa hoặc lấy từ nguồn có thật, và hỏi khi thiếu.
- Không dùng lại hình, nhạc hay chữ của kênh hay video người khác. Chỉ học cách dựng.
- Không xuất khi `check` còn lỗi hoặc chưa xem bảng hình.
- Footage ngang (16:9) cắt ra dọc: đặt `focus` hoặc dùng `cat_doc.sh` để người và điểm nhấn không bị mất.

## Skill liên quan trong máy

- `hyperframes`, `hyperframes-core`, `hyperframes-cli`: engine dựng và xuất. `build.py` sinh composition đúng chuẩn của engine này.
- `media-use`: tìm nhạc, hiệu ứng âm thanh, LUT, tách nền, chép lời.
- `music-to-video`: khi muốn video ảnh, cắt hoàn toàn theo nhạc.
- `embedded-captions`: nếu muốn thêm phụ đề cho đoạn nói.
- `ai-video-studio`: nếu người dùng muốn chỉnh tay trên giao diện editor.

**Bài học sau góp ý bản ra2 (Nhà Mình, 12/2026):**
- Nhạc ghép 2 phiên bản (chill → sôi động) dù khớp nhịp vẫn bị người dùng thấy "sốc". Ưu tiên một bài chạy liền; muốn vui hơn thì sửa bằng màu, cắt cảnh, chữ.
- Cảnh chêm iPhone quay đứng một chỗ lia qua lại thì các đoạn trông như nhau. Mỗi góc nhìn (bờ sông rộng, thác, cầu dài, nhà sàn) chỉ dùng **một lần** trong cả phim.
- Cảnh drone ngược nắng: `EXTRA="curves=all='0.04/0 0.14/0.17 0.35/0.47 0.65/0.78 1/1',vibrance=intensity=0.3"` kéo sáng tiền cảnh và bớt mờ sương (YAVG ~126).
- Chữ kể người phải đúng số người trong gia đình (hỏi nếu trong cảnh có người ngoài). Tránh câu gượng như "vẫy tay chào nhé"; dùng câu cảm xúc ("nhớ mãi / CHIỀU NAY", "bên cạnh / BỐ MẸ / ở đâu cũng là nhà").
- Chữ hoa có dấu chồng (Ề, Ố) bị cắt mất dấu nếu `background-clip:text` với line-height 1. Đã thêm padding-top cho `.ac`. Dòng viết tay `.casc` để margin-bottom -.06em để không đè dấu. Snell Roundhand tách chữ "nơi" thành "nơ i", nên tránh "ơ" giữa từ.

**Mở đầu 3 dải ngang cho short (`ba_dai`, làm cho "Nhà Mình" 12/2026):**
- `edl.json` → `"ba_dai": {"at":0,"dur":<tới ô nhịp cắt sang cảnh dọc>,"size":150,"strips":[{"src","in","at","text","hien_ngay"}]}`.
- Ba cảnh ngang (dùng thẳng asset 16:9 đã chỉnh màu của bản dài) xếp chồng trong khung dọc, mỗi dải hiện bằng một nhịp quét, kèm 1 cụm chữ của câu móc (ví dụ "NHÀ MÌNH / ĐI ĐÂU / THẾ NÀY?").
- Dải 1 đặt `hien_ngay` để khung 0 không đen. Ảnh bìa lấy ở lúc cả 3 dải đã hiện (khoảng 3,6 giây).
- `clips[0]` là cảnh lót bên dưới các dải, có `dur` bằng `ba_dai.dur`.
- Sau đó mỗi 2 ô nhịp là một cảnh dọc kèm `chukhoa`. Dùng `sub_ti_le` 0.42 để dòng nhỏ đọc được trên điện thoại.
- Chữ nằm trên nền trời trắng thì dời `y` xuống vùng núi hoặc cây.
