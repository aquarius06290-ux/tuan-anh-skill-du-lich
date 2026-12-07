#!/usr/bin/env python3
"""Dựng composition HyperFrames cho reel du lịch từ một file edl.json.

Dùng:  python3 build.py <thu_muc_du_an>
Đọc   <thu_muc_du_an>/edl.json, ghi <thu_muc_du_an>/index.html và chép font.
Xem mẫu edl.json trong ../template/edl.mau.json và giải thích trong ../references/cong-thuc-dung.md
"""
import json, os, re, shutil, sys, html

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(SKILL, "template", "fonts")
# icon ngôi nhà có trái tim (chữ khóa); nét trắng
ICON_NHA = ('<svg width="{w}" height="{w}" viewBox="0 0 64 64" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M9 30 L32 11 L55 30"/><path d="M16 25 V53 H48 V25"/>'
            '<path d="M32 47 C24 41 22 37 25 34 C27 32 30 32 32 35 C34 32 37 32 39 34 C42 37 40 41 32 47 Z" fill="#fff" stroke-width="2"/></svg>')
SIZES = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}

PIN_SVG = ('<svg viewBox="0 0 64 84" width="{w}" height="{h}"><path d="M32 2C16 2 4 14 4 30c0 21 28 51 28 51s28-30 28-51C60 14 48 2 32 2z" '
           'fill="#E53935" stroke="#fff" stroke-width="3"/><circle cx="32" cy="30" r="11" fill="#fff"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def norm_acc(acc, n):
    """Chỉ số từ tô vàng; số âm đếm từ cuối (-1 = từ cuối cùng)."""
    return {a + n if a < 0 else a for a in acc}


def main():
    proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    raw = open(os.path.join(proj, "edl.json"), encoding="utf-8").read()
    # Mẫu trong template/ có ô {{...}} (tiêu đề, câu chủ đề, tên điểm). Phải điền từ phần phỏng vấn người dùng.
    con_trong = sorted(set(re.findall(r"\{\{[^}]*\}\}", raw)))
    if con_trong:
        sys.exit("Chưa điền các ô trong edl.json: " + ", ".join(con_trong) +
                 "\nHỏi người dùng (bước Phỏng vấn trong SKILL.md) rồi thay vào, không tự bịa.")
    edl = json.loads(raw)
    W, H = SIZES.get(edl.get("format", "9:16"), (1080, 1920))
    DA = bool(edl.get("dien_anh"))   # chế độ điện ảnh: 24 hình/giây, không zoom, chữ kiểu phim, viền đen (16:9)
    FPS = edl.get("fps", 24 if DA else 30)
    clips = edl["clips"]

    # Khung hình lặp: chèn 0.1s cuối của cảnh cuối lên đầu video để vòng lặp liền mạch
    if edl.get("loop_frame"):
        last = clips[-1]
        clips = [{"src": last["src"], "in": last.get("in", 0) + last["dur"] - 0.1, "dur": 0.1,
                  "audio": False, "zoom": "none", "_loop": True}] + clips

    t = 0.0
    body, tl = [], []
    for i, c in enumerate(clips):
        if i > 0 and c.get("trans_in") in ("fade", "leak"):   # hoà hình (có/không lóe sáng): chồng lên cảnh trước
            t -= c.get("fade", 0.8)
        c["_start"] = round(t, 3)
        t += c["dur"]
    total = round(t, 3)

    # ---- cảnh quay ----
    for i, c in enumerate(clips):
        cid = f"v{i}"
        audio = c.get("audio", False)
        attrs = (f'id="{cid}" class="clip media" src="{esc(c["src"])}" playsinline '
                 f'data-start="{c["_start"]}" data-duration="{c["dur"]}" data-media-start="{c.get("in", 0)}" '
                 f'data-track-index="0" ' + (f'data-has-audio="true" data-volume="{c.get("volume", 1)}"' if audio else "muted"))
        if c.get("rate"):
            attrs += f' data-playback-rate="{c["rate"]}"'
        pos = c.get("focus", "50% 50%")
        body.append(f'<div class="wrap" id="w{i}"><video {attrs} style="object-position:{pos}"></video></div>')
        s, d = c["_start"], c["dur"]
        z = c.get("zoom", "none" if DA else "in")
        if z == "in":
            tl.append(f'tl.fromTo("#w{i}",{{scale:1}},{{scale:1.08,duration:{d},ease:"none"}},{s});')
        elif z == "out":
            tl.append(f'tl.fromTo("#w{i}",{{scale:1.1}},{{scale:1,duration:{d},ease:"none"}},{s});')
        tr = c.get("trans_in", "cut")
        if i == 0 or c.get("_loop"):
            continue
        if tr == "fade":
            f = c.get("fade", 0.8)
            tl.append(f'tl.fromTo("#w{i}",{{opacity:0}},{{opacity:1,duration:{f},ease:"sine.inOut"}},{s});')
        elif tr == "dip":   # tối dần về đen rồi sáng lên cảnh mới (giữa hook và reveal)
            tl.append(f'tl.fromTo("#dip",{{opacity:0}},{{opacity:1,duration:0.25,ease:"power1.in"}},{s - 0.25});')
            tl.append(f'tl.to("#dip",{{opacity:0,duration:0.5,ease:"power1.out"}},{s});')
        elif tr == "leak":  # hoà hình kèm vệt lóe sáng cam lướt qua (kiểu light leak)
            f = c.get("fade", 0.6)
            tl.append(f'tl.fromTo("#w{i}",{{opacity:0}},{{opacity:1,duration:{f},ease:"sine.inOut"}},{s});')
            tl.append(f'tl.fromTo("#leak",{{opacity:0,xPercent:-25}},{{opacity:0.92,xPercent:0,duration:0.45,ease:"power2.in"}},{round(s - 0.2, 3)});')
            tl.append(f'tl.to("#leak",{{opacity:0,xPercent:20,duration:1.0,ease:"sine.out"}},{round(s + 0.25, 3)});')
        elif tr == "flash":
            tl.append(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:0.9,duration:0.06}},{s - 0.06});')
            tl.append(f'tl.to("#flash",{{opacity:0,duration:0.25}},{s});')
        elif tr == "whip":  # lia nhanh: cảnh cũ trượt + nhoè, cảnh mới vào từ phía đối diện
            tl.append(f'tl.fromTo("#w{i-1}",{{x:0,filter:"blur(0px)"}},{{x:-{W*0.35},filter:"blur(18px)",duration:0.18,ease:"power2.in"}},{s - 0.18});')
            tl.append(f'tl.fromTo("#w{i}",{{x:{W*0.35},filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:0.22,ease:"power2.out"}},{s});')

    # ---- mở đầu 3 dải ngang (kiểu video mẫu): 3 cảnh ngang xếp chồng trong khung dọc, hiện lần lượt, mỗi dải một chữ ----
    bd = edl.get("ba_dai")
    if bd:
        at, dur, gap = bd.get("at", 0), bd["dur"], bd.get("gap", 8)
        n = len(bd["strips"])
        sh = (H - gap * (n - 1)) / n
        body.append(f'<div class="clip" id="bdbg" data-start="{at}" data-duration="{dur}" data-track-index="10" '
                    f'style="position:absolute;inset:0;background:#000"></div>')
        for k, s in enumerate(bd["strips"]):
            sa = s.get("at", at + k * 1.2)
            top = round(k * (sh + gap), 1)
            sd = round(at + dur - sa, 3)
            body.append(f'<div class="bd" id="bd{k}" style="top:{top}px;height:{round(sh, 1)}px">'
                        f'<video id="bdv{k}" class="clip media" src="{esc(s["src"])}" playsinline muted data-start="{sa}" data-duration="{sd}" '
                        f'data-media-start="{s.get("in", 0)}" data-track-index="{11 + k}" style="object-position:{s.get("focus", "50% 50%")}"></video></div>')
            fs = int(min(bd.get("size", 150), W * 0.84 / (len(s["text"]) * 0.5)))
            chars = "".join(f'<span class="bdc">{esc(ch) if ch != " " else "&nbsp;"}</span>' for ch in s["text"])
            body.append(f'<div class="clip bdt" id="bdt{k}" data-start="{sa}" data-duration="{sd}" data-track-index="{14 + k}" '
                        f'style="top:{top}px;height:{round(sh, 1)}px;font-size:{fs}px"><div class="bdscrim"></div><div class="bdm">{chars}</div></div>')
            if s.get("hien_ngay"):
                continue
            tl.append(f'tl.fromTo("#bd{k}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.45,ease:"power3.out"}},{sa});')
            tl.append(f'tl.fromTo("#bd{k} video",{{scale:1.12}},{{scale:1,duration:1.2,ease:"power2.out"}},{sa});')
            tl.append(f'tl.fromTo("#bdt{k} .bdc",{{opacity:0,y:{int(fs*0.25)},filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.3,stagger:0.045,ease:"power2.out"}},{round(sa + 0.15, 3)});')

    # ---- viền đen kiểu màn ảnh rộng (mặc định 2.39:1 ở chế độ điện ảnh, khung ngang) ----
    lb = edl.get("letterbox", 2.39 if (DA and W > H) else 0)
    if lb and W / lb < H:
        bh = int(round((H - W / lb) / 2))
        body.append(f'<div class="lb" style="top:0;height:{bh}px"></div><div class="lb" style="bottom:0;height:{bh}px"></div>')

    # ---- chữ kiểu phim: chữ mảnh giãn rộng, hiện mờ dần chậm, không nảy, không phản chiếu ----
    def phim_block(eid, text, sub, at, dur, y, base, track, line=True, pin=False, fade_out=True):
        longest = max(len(x) for x in text.split("|"))
        fs = int(min(base, W * 0.84 / (longest * 1.08)))
        # chữ giãn ra rồi khép lại: từng ký tự dịch theo trục x (không animate letter-spacing để khỏi giật khi xuất)
        rows = "".join('<div class="pl">' + "".join(
            f'<span class="pc" data-o="{round((k - (len(x) - 1) / 2) * 0.33 * fs, 1)}">{esc(ch) if ch != " " else "&nbsp;"}</span>'
            for k, ch in enumerate(x)) + '</div>' for x in text.split("|"))
        fsub = int(min(fs * 0.36, W * 0.8 / (max(len(sub or ""), 1) * 1.25)))
        pin_html = (f'<div class="ppin px">{PIN_SVG.format(w=int(fs * 0.55), h=int(fs * 0.72))}</div>' if pin else "")
        body.append(f'<div class="clip phim" id="{eid}" data-start="{at}" data-duration="{dur}" data-track-index="{track}" style="top:{y}%">'
                    f'<div class="pscrim px"></div>{pin_html}<div class="pmain px" style="font-size:{fs}px">{rows}</div>'
                    + (f'<div class="pline px" style="width:{int(min(W, H) * 0.42)}px"></div>' if line else "")
                    + (f'<div class="psub px" style="font-size:{fsub}px">{esc(sub)}</div>' if sub else "") + '</div>')
        tl.append(f'tl.fromTo("#{eid} .pscrim",{{opacity:0}},{{opacity:1,duration:1.2}},{at});')
        if pin:
            tl.append(f'tl.fromTo("#{eid} .ppin",{{opacity:0,y:-12}},{{opacity:1,y:0,duration:1.0,ease:"sine.out"}},{at});')
        tl.append(f'tl.fromTo("#{eid} .pmain",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:2.0,ease:"power2.out"}},{round(at + 0.2, 3)});')
        tl.append(f'tl.fromTo("#{eid} .pc",{{x:(i,t)=>parseFloat(t.dataset.o)}},{{x:0,duration:2.4,ease:"power2.out"}},{round(at + 0.2, 3)});')
        if line:
            tl.append(f'tl.fromTo("#{eid} .pline",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:0.85,duration:1.6,ease:"power2.inOut"}},{round(at + 0.8, 3)});')
        if sub:
            tl.append(f'tl.fromTo("#{eid} .psub",{{opacity:0}},{{opacity:1,duration:1.4,ease:"sine.out"}},{round(at + 1.3, 3)});')
        if fade_out:
            tl.append(f'tl.to("#{eid} .px",{{opacity:0,duration:1.0,ease:"sine.in"}},{round(at + dur - 1.0, 3)});')

    # ---- tiêu đề lớn ----
    ti = edl.get("title")
    if ti and ti.get("style", "phim" if DA else "guong") == "phim":
        phim_block("title", ti["text"], ti.get("sub", ""), ti.get("at", 8.3), ti.get("dur", 5), ti.get("y", 34),
                   ti.get("size", min(W, H) * 0.09), 2)
        ti = None
    if ti:
        txt = ti["text"]
        style = ti.get("style", "guong")  # guong | kinh | chrome | phim
        words = txt.split()
        acc = norm_acc(ti.get("accent_words", [-1]), len(words))
        at, dur = ti.get("at", 8.3), ti.get("dur", 4)
        letters = []
        k = 0
        for wi, w in enumerate(words):
            cls = "acc" if (style == "guong" and wi in acc) else ""
            for ch in w:
                letters.append(f'<span class="L {cls}" id="L{k}">{esc(ch)}</span>')
                k += 1
            if wi < len(words) - 1:
                letters.append('<span class="sp"> </span>')
        inner = "".join(letters)
        sub = f'<div class="tsub" id="tsub">{esc(ti["sub"])}</div>' if ti.get("sub") else ""
        refl = f'<div class="trefl" aria-hidden="true" data-layout-ignore>{inner.replace(" id=", " data-x=")}</div>' if style in ("guong", "kinh") else ""
        body.append(f'<div class="clip title {style}" id="title" data-start="{at}" data-duration="{dur}" data-track-index="2" '
                    f'style="top:{ti.get("y", 34)}%"><div class="tscrim tin"></div><div class="tmain">{inner}</div>{refl}{sub}</div>')
        # "hien_ngay": true → chữ hiện đủ ngay khung đầu (khung đầu làm ảnh bìa), không chạy chữ vào
        if ti.get("hien_ngay"):
            body[-1] = body[-1].replace('class="trefl', 'style="opacity:.35" class="trefl')
        else:
            if style == "kinh":  # chữ kính: từng chữ bung theo chiều dọc
                tl.append(f'tl.fromTo("#title .tmain .L",{{opacity:0,scaleY:0.05}},{{opacity:1,scaleY:1,duration:0.4,stagger:0.06,ease:"power3.out"}},{at});')
            else:
                tl.append(f'tl.fromTo("#title .tmain .L",{{opacity:0,y:30,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.35,stagger:0.07,ease:"power3.out"}},{at});')
            if style in ("guong", "kinh"):
                tl.append(f'tl.fromTo("#title .trefl",{{opacity:0}},{{opacity:0.35,duration:0.6}},{at + 0.2});')
            if sub:
                tl.append(f'tl.fromTo("#tsub",{{opacity:0,y:14,scaleX:0.85}},{{opacity:1,y:0,scaleX:1,duration:0.8,ease:"power2.out"}},{at + 0.5});')
            tl.append(f'tl.fromTo("#title .tscrim",{{opacity:0}},{{opacity:1,duration:0.4}},{at});')
        tl.append(f'tl.to("#title .tin",{{opacity:0,duration:0.4}},{at + dur - 0.4});')
        body[-1] = body[-1].replace('class="tmain"', 'class="tmain tin"').replace('class="trefl"', 'class="trefl tin"').replace('class="tsub"', 'class="tsub tin"')

    # ---- khối chữ lớn kiểu tiêu đề (câu hát, câu nhấn): trắng + vàng, từng chữ hiện, có phản chiếu ----
    def letters_html(text, acc, prefix):
        acc = norm_acc(acc, len(text.replace("|", " ").split()))
        lines, out, k, wi = text.split("|"), [], 0, 0
        for li, line in enumerate(lines):
            words, parts = line.split(), []
            for wj, w in enumerate(words):
                cls = "acc" if wi in acc else ""
                parts.append("".join(f'<span class="L {cls}" id="{prefix}L{k + n}">{esc(ch)}</span>' for n, ch in enumerate(w)))
                k += len(w); wi += 1
            out.append('<span class="sp"> </span>'.join(parts))
        return out, k

    def fit_size(text, base):
        longest = max(len(x) for x in text.split("|"))
        return int(min(base, W * 0.86 / (longest * 0.68)))

    for j, b in enumerate(edl.get("bigtexts", [])):
        bid, at, dur = f"bt{j}", b["at"], b.get("dur", 3.5)
        if b.get("style", "phim" if DA else "dong") == "phim":
            phim_block(bid, b["text"], b.get("sub", ""), at, dur, b.get("y", 24), b.get("size", min(W, H) * 0.075), 2, line=False)
            continue
        lines, n = letters_html(b["text"], b.get("accent_words", [-1]), bid)
        fs = fit_size(b["text"], b.get("size", min(W, H) * 0.13))
        rows = "".join(f'<div class="btl btx">{l}</div>' for l in lines)
        refl = f'<div class="btl btrefl btx" aria-hidden="true" data-layout-ignore>{lines[-1].replace(" id=", " data-x=")}</div>'
        body.append(f'<div class="clip bt" id="{bid}" data-start="{at}" data-duration="{dur}" data-track-index="2" '
                    f'style="top:{b.get("y", 24)}%;font-size:{fs}px"><div class="bscrim btx"></div>{rows}{refl}</div>')
        if b.get("hien_ngay"):  # hiện đủ ngay khung đầu (khung đầu làm ảnh bìa)
            body[-1] = body[-1].replace('class="btl btrefl btx"', 'style="opacity:.35" class="btl btrefl btx"')
        else:
            tl.append(f'tl.fromTo("#{bid} .bscrim",{{opacity:0}},{{opacity:1,duration:0.4}},{at});')
            tl.append(f'tl.fromTo("#{bid} .btl:not(.btrefl) .L",{{opacity:0,y:30,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.35,stagger:{min(0.07, 0.9 / max(n, 1)):.3f},ease:"power3.out"}},{at});')
            tl.append(f'tl.fromTo("#{bid} .btrefl",{{opacity:0}},{{opacity:0.35,duration:0.6}},{at + 0.3});')
        tl.append(f'tl.to("#{bid} .btx",{{opacity:0,duration:0.4}},{round(at + dur - 0.4, 3)});')

    # ---- thẻ địa điểm có hiệu ứng: ghim rơi + sóng lan, vạch sáng, tên điểm kiểu tiêu đề, dòng phụ ----
    lo = edl.get("location")
    if lo and lo.get("style", "phim" if DA else "dong") == "phim":
        phim_block("loc", lo["name"], lo.get("sub", ""), lo["at"], lo.get("dur", 5), lo.get("y", 22),
                   lo.get("size", min(W, H) * 0.075), 3, pin=True, fade_out=lo.get("fade_out", True))
        lo = None
    if lo:
        at, dur = lo["at"], lo.get("dur", 5)
        lines, n = letters_html(lo["name"], lo.get("accent_words", [-1]), "lc")
        fs = fit_size(lo["name"], lo.get("size", min(W, H) * 0.11))
        pw = int(min(W, H) * 0.085)
        body.append(
            f'<div class="clip loc" id="loc" data-start="{at}" data-duration="{dur}" data-track-index="3" style="top:{lo.get("y", 22)}%">'
            f'<div class="bscrim lcx" style="font-size:{fs}px"></div>'
            f'<div class="lpinbox lcx" style="width:{pw * 2}px;height:{int(pw * 1.45)}px">'
            + "".join(f'<div class="ripple" id="rip{r}" style="width:{pw * 2}px;height:{int(pw * 0.55)}px;margin-left:-{pw}px"></div>' for r in range(3))
            + f'<div id="lpin" style="width:{pw}px;margin-left:-{pw // 2}px">{PIN_SVG.format(w=pw, h=int(pw * 1.31))}</div></div>'
            f'<div class="locname lcx" style="font-size:{fs}px">' + "".join(f'<div class="btl">{l}</div>' for l in lines) + '</div>'
            f'<div class="lline lcx" id="lline" style="width:{int(min(W, H) * 0.6)}px"></div>'
            + (f'<div class="lsub lcx" id="lsub" style="font-size:{int(min(min(W, H) * 0.038, W * 0.86 / (len(lo["sub"]) * 1.0)))}px">{esc(lo["sub"])}</div>' if lo.get("sub") else "") + '</div>')
        tl.append(f'tl.fromTo("#loc .bscrim",{{opacity:0}},{{opacity:1,duration:0.5}},{at});')
        tl.append(f'tl.fromTo("#lpin",{{y:-{int(H * 0.12)},opacity:0,scale:0.6}},{{y:0,opacity:1,scale:1,duration:0.75,ease:"bounce.out"}},{at});')
        for r in range(3):
            tl.append(f'tl.fromTo("#rip{r}",{{opacity:0.9,scale:0.2}},{{opacity:0,scale:1.8,duration:1.2,ease:"power2.out"}},{round(at + 0.6 + r * 0.45, 3)});')
        tl.append(f'tl.fromTo("#lline",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:0.6,ease:"power3.out"}},{at + 0.8});')
        tl.append(f'tl.fromTo("#loc .locname .L",{{opacity:0,y:30,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.35,stagger:{min(0.07, 0.9 / max(n, 1)):.3f},ease:"power3.out"}},{at + 0.75});')
        if lo.get("sub"):
            tl.append(f'tl.fromTo("#lsub",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.6,ease:"power2.out"}},{at + 1.4});')
        tl.append(f'tl.to("#lpin",{{y:-10,duration:0.6,yoyo:true,repeat:3,ease:"sine.inOut"}},{at + 1.6});')
        if lo.get("fade_out", True):
            tl.append(f'tl.to("#loc .lcx",{{opacity:0,duration:0.4}},{round(at + dur - 0.4, 3)});')

    # ---- ghim địa điểm (dạng đơn giản) ----
    for j, p in enumerate(edl.get("pins", [])):
        body.append(f'<div class="clip pin" id="pin{j}" data-start="{p["at"]}" data-duration="{p.get("dur", 3)}" data-track-index="3" style="top:{p.get("y", 16)}%">'
                    f'<div class="pinicon" id="pini{j}">{PIN_SVG.format(w=74, h=97)}</div><div class="pintext" id="pint{j}">{esc(p["text"])}</div></div>')
        tl.append(f'tl.fromTo("#pini{j}",{{scale:0,y:-40}},{{scale:1,y:0,duration:0.45,ease:"back.out(2.2)"}},{p["at"]});')
        tl.append(f'tl.fromTo("#pint{j}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.35}},{p["at"] + 0.2});')

    # ---- nhãn lịch trình (viên vàng) ----
    for j, d in enumerate(edl.get("days", [])):
        body.append(f'<div class="clip day" id="day{j}" data-start="{d["at"]}" data-duration="{d.get("dur", 3)}" data-track-index="4" style="top:{d.get("y", 20)}%">'
                    f'<div class="pill {d.get("style", "vang")}" id="pill{j}"><div>{esc(d["text"])}</div>' + (f'<div>{esc(d["text2"])}</div>' if d.get("text2") else '') + '</div></div>')
        tl.append(f'tl.fromTo("#pill{j}",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},{d["at"]});')

    # ---- số đánh dấu đỉnh/điểm ----
    for j, m in enumerate(edl.get("markers", [])):
        body.append(f'<div class="clip mk" id="mk{j}" data-start="{m["at"]}" data-duration="{m.get("dur", 3)}" data-track-index="5" '
                    f'style="left:{m["x"]*100}%;top:{m["y"]*100}%"><span id="mks{j}">{esc(m["label"])}</span></div>')
        tl.append(f'tl.fromTo("#mks{j}",{{scale:0}},{{scale:1,duration:0.3,ease:"back.out(3)"}},{m["at"]});')

    # ---- chữ khóa (kiểu video mẫu): icon nhỏ, 2–4 chữ lớn đứng hẹp gõ ra từng ký tự, dòng nhỏ hiện dần từng chữ ----
    for j, k in enumerate(edl.get("chukhoa", [])):
        at, dur, y = k["at"], k.get("dur", 4.5), k.get("y", 12)
        txt = k["text"]
        fs = int(min(k.get("size", min(W, H) * 0.115), W * 0.86 / (len(txt) * 0.5)))
        chars = "".join(f'<span class="kc">{esc(ch) if ch != " " else "&nbsp;"}</span>' for ch in txt)
        words = (k.get("sub") or "").split()
        sub = "".join(f'<span class="kw">{esc(w)}</span>' for w in words)
        fsub = int(min(fs * k.get("sub_ti_le", 0.35), W * 0.8 / (max(len(k.get("sub") or ""), 1) * 0.52)))
        ic = f'<div class="khic kx">{ICON_NHA.format(w=int(fs * 0.8))}</div>' if k.get("icon", True) else ""
        body.append(f'<div class="clip kh" id="kh{j}" data-start="{at}" data-duration="{dur}" data-track-index="2" style="top:{y}%">'
                    f'<div class="khscrim kx"></div>{ic}<div class="khm kx" style="font-size:{fs}px">{chars}</div>'
                    + (f'<div class="khs kx" style="font-size:{fsub}px">{sub}</div>' if words else "") + '</div>')
        tl.append(f'tl.fromTo("#kh{j} .khscrim",{{opacity:0}},{{opacity:1,duration:0.6}},{at});')
        if k.get("icon", True):
            tl.append(f'tl.fromTo("#kh{j} .khic",{{opacity:0,y:-14,scale:0.7}},{{opacity:1,y:0,scale:1,duration:0.5,ease:"back.out(2)"}},{at});')
        tl.append(f'tl.fromTo("#kh{j} .kc",{{opacity:0,y:{int(fs*0.22)},filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.35,stagger:0.04,ease:"power2.out"}},{round(at + 0.12, 3)});')
        if words:
            st = round(min(0.22, max(0.08, (dur - 2.2) / len(words))), 3)
            tl.append(f'tl.fromTo("#kh{j} .kw",{{opacity:0,y:6}},{{opacity:1,y:0,duration:0.3,stagger:{st},ease:"sine.out"}},{round(at + 0.6, 3)});')
        if k.get("fade_out", True):
            tl.append(f'tl.to("#kh{j} .kx",{{opacity:0,duration:0.5,ease:"sine.in"}},{round(at + dur - 0.5, 3)});')

    # ---- chữ nghệ thuật (phim "Nhà Mình"): A viết tay + chữ in, B tạp chí Didot, C chữ khổng lồ sau núi ----
    def spread(txt, fs, k=0.28):
        return "".join(f'<span class="ac" data-o="{round((i - (len(txt) - 1) / 2) * k * fs, 1)}">{esc(ch) if ch != " " else "&nbsp;"}</span>' for i, ch in enumerate(txt))
    for j, k in enumerate(edl.get("chu_a", [])):   # A: dòng viết tay vắt lên chữ in lớn
        at, dur, eid = k["at"], k.get("dur", 5), f"ca{j}"
        fs = int(min(k.get("size", 170), W * 0.8 / (len(k["text"]) * 0.75)))
        left = k.get("x", 0); width = k.get("w", W)
        body.append(f'<div class="clip ca" id="{eid}" data-start="{at}" data-duration="{dur}" data-track-index="2" style="top:{k.get("y", 9)}%;left:{left}px;width:{width}px">'
                    f'<div class="cascrim ax"></div>'
                    f'<div class="casc ax" style="font-size:{int(fs*0.72)}px;margin-left:{-int(fs*k.get("lech", 1.6))}px">{esc(k["script"])}</div>'
                    f'<div class="cam ax" style="font-size:{fs}px">{spread(k["text"], fs)}</div>'
                    f'<div class="caln ax" style="width:{int(fs*3.2)}px"></div>'
                    + (f'<div class="casub ax" style="font-size:{int(min(fs*0.16, 30))}px">{esc(k["sub"].upper())}</div>' if k.get("sub") else "") + '</div>')
        tl.append(f'tl.fromTo("#{eid} .cascrim",{{opacity:0}},{{opacity:1,duration:0.7}},{at});')
        tl.append(f'tl.fromTo("#{eid} .casc",{{clipPath:"inset(-20% 100% -40% -5%)",opacity:1}},{{clipPath:"inset(-20% -5% -40% -5%)",duration:1.0,ease:"power1.inOut"}},{at});')
        tl.append(f'tl.fromTo("#{eid} .ac",{{opacity:0,y:{int(fs*0.25)},x:(i,t)=>parseFloat(t.dataset.o)}},{{opacity:1,y:0,x:0,duration:1.1,ease:"power3.out",stagger:0.03}},{round(at + 0.35, 3)});')
        tl.append(f'tl.fromTo("#{eid} .caln",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"power2.inOut"}},{round(at + 0.8, 3)});')
        if k.get("sub"):
            tl.append(f'tl.fromTo("#{eid} .casub",{{opacity:0,y:8}},{{opacity:1,y:0,duration:0.7}},{round(at + 1.1, 3)});')
        tl.append(f'tl.to("#{eid} .ax",{{opacity:0,y:-10,duration:0.45,ease:"sine.in"}},{round(at + dur - 0.45, 3)});')

    for j, k in enumerate(edl.get("chu_b", [])):   # B: tiêu đề kiểu bìa tạp chí
        at, dur, eid = k["at"], k.get("dur", 6), f"cb{j}"
        body.append(f'<div class="clip cb" id="{eid}" data-start="{at}" data-duration="{dur}" data-track-index="2" style="top:{k.get("y", 10)}%">'
                    f'<div class="cbvig bx"></div><div class="cbdate bx">{esc(k.get("date", ""))}</div>'
                    f'<div class="cbm bx" style="font-size:{k.get("size", 230)}px">{esc(k["text"])}</div>'
                    f'<div class="cbrow bx"><div class="cbhl"></div><div class="cbsub">{esc(k.get("sub", ""))}</div><div class="cbhl"></div></div></div>')
        tl.append(f'tl.fromTo("#{eid} .cbvig",{{opacity:0}},{{opacity:1,duration:1}},{at});')
        tl.append(f'tl.fromTo("#{eid} .cbdate",{{opacity:0,y:-10}},{{opacity:1,y:0,duration:1.2,ease:"power2.out"}},{at});')
        tl.append(f'tl.fromTo("#{eid} .cbm",{{opacity:0,y:24,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:1.6,ease:"power2.out"}},{round(at + 0.3, 3)});')
        tl.append(f'tl.fromTo("#{eid} .cbhl",{{scaleX:0}},{{scaleX:1,duration:1.0,ease:"power2.inOut"}},{round(at + 1.0, 3)});')
        tl.append(f'tl.fromTo("#{eid} .cbsub",{{opacity:0}},{{opacity:1,duration:1.0}},{round(at + 1.2, 3)});')
        tl.append(f'tl.to("#{eid} .bx",{{opacity:0,duration:0.8,ease:"sine.in"}},{round(at + dur - 0.8, 3)});')

    for j, k in enumerate(edl.get("chu_c", [])):   # C: chữ khổng lồ nằm sau núi (lớp núi tách sẵn đè lên chữ)
        at, dur, eid = k["at"], k.get("dur", 5), f"cc{j}"
        ci = next(i for i, c in enumerate(clips) if c["src"] == k["clip"])
        fg_at = round(clips[ci]["_start"] + k["t0"] - clips[ci].get("in", 0), 3)
        body.append(f'<div class="clip ccbig" id="{eid}" data-start="{at}" data-duration="{dur}" data-track-index="2" '
                    f'style="left:{k.get("x", 980)}px;width:{k.get("w", 880)}px;top:{k.get("y", 225)}px;font-size:{k.get("size", 232)}px"><span class="ccb">{esc(k["text"])}</span></div>')
        body.append(f'<div class="wrap fgw"><video id="{eid}fg" class="clip media" src="{esc(k["fg"])}" playsinline muted data-start="{fg_at}" '
                    f'data-duration="{k["fg_dur"]}" data-media-start="0" data-track-index="1"></video></div>')
        body.append(f'<div class="clip ccs" id="{eid}s" data-start="{at}" data-duration="{dur}" data-track-index="3" '
                    f'style="left:{k.get("sx", 1150)}px;top:{k.get("sy", 455)}px;font-size:{k.get("ssize", 150)}px">{esc(k["script"])}</div>')
        tl.append(f'tl.fromTo("#{eid} .ccb",{{opacity:0,y:{int(H*0.16)}}},{{opacity:0.94,y:0,duration:1.8,ease:"power3.out"}},{at});')
        tl.append(f'tl.fromTo("#{eid}s",{{clipPath:"inset(-20% 100% -40% -5%)"}},{{clipPath:"inset(-20% -5% -40% -5%)",duration:1.0,ease:"power1.inOut"}},{round(at + 1.1, 3)});')
        tl.append(f'tl.to(["#{eid} .ccb","#{eid}s"],{{opacity:0,duration:0.6,ease:"sine.in"}},{round(at + dur - 0.6, 3)});')

    lo2 = edl.get("dia_diem_didot")   # thẻ địa điểm cùng tông với tiêu đề B
    if lo2:
        at, dur = lo2["at"], lo2.get("dur", 5)
        body.append(f'<div class="clip cb" id="ld" data-start="{at}" data-duration="{dur}" data-track-index="3" style="top:{lo2.get("y", 9)}%">'
                    f'<div class="cbvig"></div><div class="ldpin">{PIN_SVG.format(w=58, h=76)}</div>'
                    f'<div class="cbm" style="font-size:{lo2.get("size", 150)}px">{esc(lo2["name"])}</div>'
                    f'<div class="cbrow"><div class="cbhl"></div><div class="cbsub" style="font-size:{lo2.get("sub_size", 30)}px">{esc(lo2.get("sub", ""))}</div><div class="cbhl"></div></div></div>')
        tl.append(f'tl.fromTo("#ld .cbvig",{{opacity:0}},{{opacity:1,duration:0.6}},{at});')
        tl.append(f'tl.fromTo("#ld .ldpin",{{y:-160,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"bounce.out"}},{at});')
        tl.append(f'tl.fromTo("#ld .cbm",{{opacity:0,scale:0.86,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.9,ease:"back.out(1.6)"}},{round(at + 0.45, 3)});')
        tl.append(f'tl.fromTo("#ld .cbhl",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"power2.out"}},{round(at + 0.9, 3)});')
        tl.append(f'tl.fromTo("#ld .cbsub",{{opacity:0}},{{opacity:1,duration:0.8}},{round(at + 1.0, 3)});')

    # ---- chữ phụ (câu nói/ chú thích ngắn) ----
    for j, n in enumerate(edl.get("notes", [])):
        body.append(f'<div class="clip note" id="nt{j}" data-start="{n["at"]}" data-duration="{n.get("dur", 2.5)}" data-track-index="6" style="top:{n.get("y", 72)}%">'
                    f'<div class="ntxt" id="ntx{j}">{esc(n["text"])}</div></div>')
        tl.append(f'tl.fromTo("#ntx{j}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{n["at"]});')

    # ---- nhạc ----
    mu = edl.get("music")
    if mu:
        mstart = mu.get("start", 0)
        mdur = round(total - mstart, 3)
        fi, fo, vol = mu.get("fade_in", 0.6), mu.get("fade_out", 0.8), mu.get("volume", 0.8)
        pts = [(0, 0), (fi, vol)]
        # "lang": các khoảng lặng [t0, t1] tính theo giây trên video: nhạc lắng xuống rồi bùng lại đúng t1
        for t0, t1 in sorted(mu.get("lang", [])):
            a, b = t0 - mstart, t1 - mstart
            pts += [(a - 0.5, vol), (a, vol * 0.06), (b - 0.04, vol * 0.06), (b, vol)]
        pts += [(max(fi, mdur - fo), vol), (mdur, 0)]
        pts = [p for p in pts if 0 <= p[0] <= mdur]
        auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [
            {"t": round(t, 3), "v": round(v, 3)} for t, v in pts]}]})
        body.append(f'<audio id="music" src="{esc(mu["src"])}" data-start="{mstart}" data-duration="{mdur}" data-media-start="{mu.get("in", 0)}" '
                    f'data-track-index="7" data-volume="{vol}" data-automation=\'{auto}\'></audio>')

    # ---- âm thanh nền và tiếng động (gió, suối, chim, tiếng vút ở cú chuyển...) ----
    for j, a in enumerate(edl.get("am_thanh", [])):
        at, dur, vol = a["at"], a["dur"], a.get("volume", 0.5)
        fi, fo = a.get("fade_in", 0.8), a.get("fade_out", 0.8)
        auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [
            {"t": 0, "v": 0 if fi else vol}, {"t": min(fi, dur), "v": vol}, {"t": round(max(fi, dur - fo), 3), "v": vol}, {"t": dur, "v": 0 if fo else vol}]}]})
        body.append(f'<audio id="am{j}" src="{esc(a["src"])}" data-start="{at}" data-duration="{dur}" data-media-start="{a.get("in", 0)}" '
                    f'data-track-index="{8 + j}" data-volume="{vol}" data-automation=\'{auto}\'></audio>')

    if edl.get("fade_from_black"):
        tl.append(f'tl.fromTo("#blk",{{opacity:1}},{{opacity:0,duration:{edl["fade_from_black"]},ease:"sine.out"}},0);')
    if edl.get("fade_to_black"):
        fb = edl["fade_to_black"]
        tl.append(f'tl.fromTo("#blk",{{opacity:0}},{{opacity:1,duration:{fb},ease:"sine.in",immediateRender:{"false" if edl.get("fade_from_black") else "true"}}},{round(total - fb, 3)});')
    body.append('<div id="blk" class="fx" style="background:#000"></div>')
    body.append('<div id="dip" class="fx" style="background:#000"></div><div id="flash" class="fx" style="background:#fff"></div>'
                '<div id="leak" class="fx" style="background:radial-gradient(ellipse 65% 95% at 35% 40%,rgba(255,214,150,1) 0%,rgba(255,150,60,.8) 32%,rgba(255,90,30,.35) 58%,rgba(255,60,20,0) 78%);mix-blend-mode:screen"></div>')

    tf = edl.get("title_font", "BVP")
    nch = max(1, len((edl.get("title") or {}).get("text", "")))
    fit = lambda base: int(min(base, W * 0.86 / (nch * 0.68)))  # co chữ cho vừa khung
    fs_g, fs_c = fit(W * 0.15), fit(W * 0.24)
    nsub = max(1, len((edl.get("title") or {}).get("sub", "")))
    fs_sub = int(min(min(W, H) * 0.045, W * 0.86 / (nsub * 1.0)))  # chữ phụ giãn 0.35em, co cho vừa 1 dòng
    if (edl.get("title") or {}).get("size"):
        fs_g = fs_c = int(edl["title"]["size"])
    page = f"""<!doctype html>
<html lang="vi"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<title>{esc(edl.get("name", "Reel du lịch"))}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face{{font-family:"BVP";src:url("fonts/BeVietnamPro-ExtraBold.ttf");font-weight:800}}
@font-face{{font-family:"BVP";src:url("fonts/BeVietnamPro-Bold.ttf");font-weight:700}}
@font-face{{font-family:"BVP";src:url("fonts/BeVietnamPro-SemiBold.ttf");font-weight:600}}
body{{margin:0;background:#000;font-family:"BVP",sans-serif}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:#000}}
.wrap{{position:absolute;inset:0;overflow:hidden}}
.bd{{position:absolute;left:0;width:100%;overflow:hidden}}
.bdt{{position:absolute;left:0;width:100%;display:flex;align-items:center;justify-content:center}}
.bdscrim{{position:absolute;inset:0;background:radial-gradient(ellipse 70% 55% at 50% 50%,rgba(0,0,0,.32),rgba(0,0,0,0) 75%)}}
.bdm{{position:relative;font-family:"KH";color:#fff;line-height:1.1;padding-top:.2em;white-space:nowrap;letter-spacing:.04em;text-shadow:0 2px 3px rgba(0,0,0,.35),0 6px 22px rgba(0,0,0,.5)}}
.bdc{{display:inline-block}}
.media{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.fx{{position:absolute;inset:0;opacity:0;pointer-events:none}}
.title{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.tscrim{{position:absolute;left:-10%;right:-10%;top:-60%;height:{int(W*0.5)}px;background:radial-gradient(ellipse at center,rgba(0,0,0,.42) 0%,rgba(0,0,0,.18) 45%,transparent 72%);pointer-events:none}}
.tmain,.trefl,.tsub{{position:relative}}
.tmain,.trefl{{display:flex;justify-content:center;white-space:nowrap}}
.L{{display:inline-block;font-weight:800;line-height:1}}
.sp{{display:inline-block;width:{int(W*0.045)}px}}
.guong .L{{font-size:{fs_g}px;color:#fff;text-shadow:0 2px 3px rgba(0,0,0,.35),0 6px 22px rgba(0,0,0,.45)}}
.guong .L.acc{{color:#FFC21A}}
.kinh .L{{font-size:{fs_g}px;font-weight:700;color:rgba(255,255,255,.18);-webkit-text-stroke:3px #fff;paint-order:stroke fill;filter:drop-shadow(0 3px 8px rgba(0,0,0,.45))}}
.kinh .trefl{{transform:scaleY(-1);margin-top:-0.18em;opacity:0;-webkit-mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%);mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%)}}
.guong .trefl{{transform:scaleY(-1);margin-top:-0.18em;opacity:0;-webkit-mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%);mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%)}}
.chrome .L{{font-size:{fs_c}px;line-height:1.3;padding-top:0.12em;background:linear-gradient(180deg,#ffffff 0%,#e9edf0 38%,#8d969e 52%,#f4f6f7 70%,#b9c0c6 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}}
.tsub{{margin-top:6px;font-weight:700;font-size:{fs_sub}px;color:#fff;letter-spacing:.35em;white-space:nowrap;text-align:center;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.bt,.loc{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.btl{{position:relative;display:flex;justify-content:center;white-space:nowrap}}
.btl+.btl{{margin-top:0.16em}}
.bt .L,.locname .L{{font-size:1em;color:#fff;text-shadow:0 2px 3px rgba(0,0,0,.35),0 6px 22px rgba(0,0,0,.45)}}
.bt .L.acc,.locname .L.acc{{color:#FFC21A;text-shadow:0 0 2px rgba(0,0,0,.7),0 2px 4px rgba(0,0,0,.5),0 6px 22px rgba(0,0,0,.5)}}
.bt .sp,.locname .sp{{width:0.3em}}
.btl.btrefl{{transform:scaleY(-1);margin-top:-0.2em;opacity:0;-webkit-mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%);mask-image:linear-gradient(to top,rgba(0,0,0,.9),transparent 70%)}}
.bscrim{{position:absolute;left:-15%;right:-15%;top:-1.2em;bottom:-1.2em;background:radial-gradient(ellipse at center,rgba(0,0,0,.5) 0%,rgba(0,0,0,.24) 45%,transparent 72%);pointer-events:none}}
.lpinbox{{position:relative}}
.ripple{{position:absolute;left:50%;bottom:0;border:4px solid rgba(255,255,255,.9);border-radius:50%;box-sizing:border-box;opacity:0}}
#lpin{{position:absolute;left:50%;bottom:6%;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}}
.locname{{position:relative;margin-top:0.1em}}
.lline{{position:relative;height:4px;margin-top:14px;background:linear-gradient(90deg,transparent,#fff 20%,#FFC21A 50%,#fff 80%,transparent)}}
.lsub{{position:relative;margin-top:14px;font-weight:700;font-size:{int(min(W, H) * 0.036)}px;color:#fff;letter-spacing:.35em;white-space:nowrap;text-shadow:0 2px 10px rgba(0,0,0,.7)}}
.pin{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.pintext{{margin-top:8px;font-weight:800;font-size:{int(min(W,H)*0.036)}px;color:#fff;text-transform:uppercase;text-shadow:0 2px 8px rgba(0,0,0,.75);max-width:80%;text-align:center}}
.day{{position:absolute;left:0;right:0;display:flex;justify-content:center}}
.pill{{background:#FFE14D;color:#111;font-weight:800;font-size:{int(W*0.032)}px;padding:14px 26px;border-radius:16px;max-width:82%;text-align:center;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.pill.do{{background:none;box-shadow:none;color:#E8202A;-webkit-text-stroke:5px #fff;paint-order:stroke fill;font-size:{int(W*0.042)}px;line-height:1.15;text-transform:uppercase;padding:0}}
.mk{{position:absolute;width:0;height:0}}
.mk span{{position:absolute;transform-origin:center;left:-0.3em;top:-0.6em;display:block;font-weight:800;font-size:{int(W*0.06)}px;color:#E53935;-webkit-text-stroke:3px #fff;paint-order:stroke fill}}
.lb{{position:absolute;left:0;right:0;background:#000;pointer-events:none}}
.phim{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.pscrim{{position:absolute;left:-10%;right:-10%;top:-90%;bottom:-90%;background:radial-gradient(ellipse at center,rgba(0,0,0,.44) 0%,rgba(0,0,0,.2) 45%,transparent 70%);pointer-events:none}}
.pmain{{position:relative;display:flex;flex-direction:column;align-items:center;font-weight:600;color:#F4EFE4;letter-spacing:.42em;margin-right:-.42em;text-transform:uppercase;line-height:1.25;text-shadow:0 2px 14px rgba(0,0,0,.55)}}
.pl{{white-space:nowrap}}
.pc{{display:inline-block}}
.pline{{position:relative;height:2px;margin-top:.9em;background:linear-gradient(90deg,transparent,#F4EFE4 25%,#E9C98A 50%,#F4EFE4 75%,transparent)}}
.psub{{position:relative;margin-top:.9em;font-weight:600;color:#E9DFC9;letter-spacing:.6em;margin-right:-.6em;white-space:nowrap;text-transform:uppercase;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.ppin{{position:relative;margin-bottom:.4em;filter:drop-shadow(0 4px 8px rgba(0,0,0,.45))}}
@font-face{{font-family:"KH";src:local("Avenir Next Condensed Demi Bold"),local("AvenirNextCondensed-DemiBold")}}
@font-face{{font-family:"KS";src:local("Avenir Next Medium"),local("AvenirNext-Medium")}}
.kh{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.khscrim{{position:absolute;left:12%;right:12%;top:-35%;bottom:-35%;background:radial-gradient(ellipse at center,rgba(0,0,0,.40) 0%,rgba(0,0,0,.18) 50%,transparent 72%);pointer-events:none}}
.khic{{position:relative;margin-bottom:6px;filter:drop-shadow(0 3px 8px rgba(0,0,0,.45))}}
.khm{{position:relative;font-family:"KH";color:#fff;line-height:1.08;white-space:nowrap;letter-spacing:.02em;text-shadow:0 2px 3px rgba(0,0,0,.3),0 6px 20px rgba(0,0,0,.42)}}
.kc,.kw{{display:inline-block}}
.khs{{position:relative;margin-top:.3em;font-family:"KS";color:#fff;white-space:nowrap;text-shadow:0 1px 2px rgba(0,0,0,.8),0 2px 10px rgba(0,0,0,.7)}}
.kw{{margin:0 .13em}}
.ca{{position:absolute;display:flex;flex-direction:column;align-items:center}}
.cascrim{{position:absolute;left:-10%;right:-10%;top:-25%;bottom:-35%;background:radial-gradient(ellipse at center,rgba(0,0,0,.38),rgba(0,0,0,.14) 45%,transparent 68%);pointer-events:none}}
.casc{{position:relative;z-index:2;font-family:"SNR";color:#FFE7B8;line-height:1;margin-bottom:-.06em;white-space:nowrap;text-shadow:0 2px 4px rgba(0,0,0,.35),0 4px 22px rgba(0,0,0,.55)}}
.cam{{position:relative;font-family:"KH";line-height:1;white-space:nowrap;letter-spacing:.2em;margin-right:-.2em;filter:drop-shadow(0 4px 14px rgba(0,0,0,.45))}}
.ac{{display:inline-block;padding-top:.32em;margin-top:-.32em;background:linear-gradient(180deg,#fff 55%,#F3D9A4);-webkit-background-clip:text;background-clip:text;color:transparent}}
.caln{{position:relative;height:2px;margin:.28em 0 .22em;background:linear-gradient(90deg,transparent,#F7DDA6,transparent)}}
.casub{{position:relative;font-family:"KS";color:#fff;letter-spacing:.42em;margin-right:-.42em;white-space:nowrap;text-shadow:0 2px 10px rgba(0,0,0,.65)}}
@font-face{{font-family:"DDI";src:local("Didot Italic"),local("Didot-Italic")}}
@font-face{{font-family:"DDR";src:local("Didot"),local("Didot-Regular")}}
@font-face{{font-family:"SNR";src:local("Snell Roundhand"),local("SnellRoundhand")}}
.cb{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}}
.cbvig{{position:absolute;left:10%;right:10%;top:-30%;bottom:-40%;background:radial-gradient(ellipse at center,rgba(0,0,0,.3),transparent 62%);pointer-events:none}}
.cbdate{{position:relative;font-family:"KS";font-size:26px;color:#fff;letter-spacing:.42em;margin-bottom:14px;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.cbm{{position:relative;font-family:"DDI";color:#fff;line-height:1;white-space:nowrap;text-shadow:0 3px 24px rgba(0,0,0,.45)}}
.cbrow{{position:relative;display:flex;align-items:center;gap:28px;margin-top:20px}}
.cbhl{{width:170px;height:1.5px;background:rgba(255,255,255,.9)}}
.cbsub{{font-family:"DDR";font-size:30px;letter-spacing:.38em;color:#fff;white-space:nowrap;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.ldpin{{position:relative;margin-bottom:6px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}}
.ccbig{{position:absolute;text-align:center;white-space:nowrap;line-height:1;font-family:"KH";letter-spacing:.06em;color:#fff}}
.ccb{{display:inline-block}}
.ccs{{position:absolute;font-family:"SNR";color:#FFE7B8;line-height:1;white-space:nowrap;text-shadow:0 2px 4px rgba(0,0,0,.4),0 4px 24px rgba(0,0,0,.6)}}
.note{{position:absolute;left:0;right:0;display:flex;justify-content:center}}
.ntxt{{font-weight:700;font-size:{int(min(W,H)*0.045)}px;color:#fff;text-align:center;max-width:84%;text-shadow:0 3px 12px rgba(0,0,0,.8)}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="{W}" data-height="{H}" data-fps="{FPS}" data-duration="{total}">
{chr(10).join(body)}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(tl)}
window.__timelines["main"] = tl;
</script></body></html>
"""
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(page)
    os.makedirs(os.path.join(proj, "fonts"), exist_ok=True)
    for f in os.listdir(FONTS):
        shutil.copy2(os.path.join(FONTS, f), os.path.join(proj, "fonts", f))
    print(f"Đã dựng {proj}/index.html — {len(clips)} cảnh, dài {total}s, khung {W}x{H}")


if __name__ == "__main__":
    main()
