"""Build one week of the Dunong posting kit: MP4 reels and JPG image posts from a week spec.

Usage:  python3 scripts/kit/build.py kit/weeks/2026-12-17.json [post-id ...]

The spec lists posts; each reel has slides, each image has a layout. Screens come from
kit/src/ (real screenshots of the Dunong sites). Output goes to kit/media/<week id>/.
Reels: 1080x1920, 30 fps, H.264 + AAC, music from scripts/kit/music.mp3.
"""
import json, os, sys, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "kit", "src")
FONTS = os.path.join(HERE, "fonts")
MUSIC = os.path.join(HERE, "music.mp3")
W, H, FPS, FADE = 1080, 1920, 30, 0.35

PAL = {  # bg, accent, text, second accent
    "agapay": ("#0F1E3A", "#E3C786", "#FFF6E0", "#40E0D0"),
    "laro":   ("#10233A", "#8FCF6A", "#FFF6E0", "#E3C786"),
    "basa":   ("#0E2A33", "#5FD3C6", "#F4FBF9", "#F2B84B"),
    "bantay": ("#1F1A2E", "#F07A5A", "#FFF4EE", "#F2C14E"),
    "presyo": ("#0F2747", "#7FB2F0", "#F3F8FF", "#F2B84B"),
    "dunong": ("#13294B", "#F2B84B", "#FFF8EA", "#5FD3C6"),
    "asenso": ("#0F2A1C", "#7BD389", "#F3FBF5", "#F2C14E"),
    "damayan": ("#1E1A14", "#E3C786", "#FFF8EA", "#B9A7E6"),
    "balita": ("#0E1F3D", "#F2B705", "#FFF8E6", "#5AA9FF"),
}
URLS = {"agapay": "agapay.dunong.org", "laro": "laro.dunong.org", "basa": "basa.dunong.org",
        "bantay": "bantay.dunong.org", "presyo": "presyo.dunong.org", "dunong": "dunong.org",
        "asenso": "asenso.dunong.org", "damayan": "damayan.dunong.org", "balita": "balita.dunong.org"}
NAMES = {"agapay": "Dunong Agapay", "laro": "Dunong Laro", "basa": "Dunong Basa", "bantay": "Dunong Bantay",
         "presyo": "Dunong Presyo", "dunong": "Dunong",
         "asenso": "Dunong Asenso", "damayan": "Dunong Damayan", "balita": "Balitang Panalo"}


# The peso sign (U+20B1) is not in the latin font files; draw it with Plus Jakarta Sans (latin-ext).
_otext, _olen = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength
def _peso_font(f):
    w = "800" if any(k in getattr(f, "path", "") for k in ("-800-", "-700-", "dm-serif")) else "500"
    return ImageFont.truetype(os.path.join(FONTS, f"plus-jakarta-sans-latin-ext-{w}-normal.woff"), f.size)
def _runs(text):
    out, cur = [], ""
    for ch in text:
        if ch == "\u20b1":
            if cur: out.append((cur, False)); cur = ""
            out.append((ch, True))
        else: cur += ch
    if cur: out.append((cur, False))
    return out
def _text(self, xy, text, fill=None, font=None, *a, **kw):
    if font is None or "\u20b1" not in str(text): return _otext(self, xy, text, fill, font, *a, **kw)
    x, y = xy; pf = _peso_font(font)
    for r, peso in _runs(str(text)):
        f = pf if peso else font
        _otext(self, (x, y), r, fill, f, *a, **kw); x += _olen(self, r, font=f)
def _len(self, text, font=None, *a, **kw):
    if font is None or "\u20b1" not in str(text): return _olen(self, text, font, *a, **kw)
    pf = _peso_font(font)
    return sum(_olen(self, r, font=pf if peso else font) for r, peso in _runs(str(text)))
ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = _text, _len

# Font themes rotate by season (kit/calendar.json); "classic" is the default.
THEMES = {
    "classic":   {"head": "outfit-latin-800-normal.woff", "bold": "outfit-latin-700-normal.woff", "semi": "outfit-latin-600-normal.woff",
                  "body": "inter-latin-500-normal.woff", "bodyb": "inter-latin-700-normal.woff", "pill": 1.0},
    "modern":    {"head": "poppins-latin-800-normal.woff", "bold": "poppins-latin-700-normal.woff", "semi": "poppins-latin-600-normal.woff",
                  "body": "poppins-latin-500-normal.woff", "bodyb": "poppins-latin-700-normal.woff", "pill": 0.5},
    "editorial": {"head": "dm-serif-display-latin-400-normal.woff", "bold": "plus-jakarta-sans-latin-800-normal.woff",
                  "semi": "plus-jakarta-sans-latin-700-normal.woff", "body": "plus-jakarta-sans-latin-500-normal.woff",
                  "bodyb": "plus-jakarta-sans-latin-700-normal.woff", "pill": 0.15},
    "warm":      {"head": "fraunces-latin-800-normal.woff", "bold": "nunito-latin-800-normal.woff", "semi": "nunito-latin-700-normal.woff",
                  "body": "nunito-latin-600-normal.woff", "bodyb": "nunito-latin-800-normal.woff", "pill": 1.0},
}
THEME = {"name": "classic"}
_fc = {}
def font(kind, size):
    f = THEMES[THEME["name"]][kind]
    k = (f, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, f), size)
    return _fc[k]

def season_for(date):
    """Merge every kit/calendar.json entry whose from..to covers date (later entries win):
    fonts (theme), set (background-set suffix such as "-s2"), season (seasonal background key)."""
    out = {"fonts": "classic", "set": "", "season": None}
    fp = os.path.join(ROOT, "kit", "calendar.json")
    if not os.path.exists(fp): return out
    for e in json.load(open(fp, encoding="utf-8")):
        if e["from"] <= date <= e["to"]:
            for k in ("fonts", "set", "season"):
                if k in e: out[k] = e[k]
    return out

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def wrap(d, text, fnt, maxw):
    out = []
    for para in str(text).split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if d.textlength(t, font=fnt) <= maxw or not line: line = t
            else: out.append(line); line = w
        out.append(line)
    return out

def text_block(d, xy, text, fnt, fill, maxw, gap=1.12, align="left"):
    x, y = xy; lines = wrap(d, text, fnt, maxw); lh = int(fnt.size * gap)
    for ln in lines:
        lx = x if align == "left" else x + (maxw - d.textlength(ln, font=fnt)) / 2
        d.text((lx, y), ln, font=fnt, fill=fill); y += lh
    return y

def fit_font(d, text, kind, size, maxw, maxlines):
    while size > 30:
        if len(wrap(d, text, font(kind, size), maxw)) <= maxlines: break
        size -= 4
    return font(kind, size)

def logo(size):
    im = Image.open(os.path.join(SRC, "dunong-logo.webp")).convert("RGB").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), size // 4, fill=255)
    return im, m

BG_DIR = os.path.join(SRC, "bg")
CUR_BG = {"key": None}  # set per post: post["bg"] or its strand

def photo_bg(key, w, h):
    """Themed photo background kit/src/bg/<key>-v.jpg (9:16) or -p.jpg (4:5), cover-cropped (keep top-right),
    darkened a little so white text stays readable. None if the file is missing."""
    if not key: return None
    tall = h / w > 1.5; sfx = CUR_BG.get("set", "")
    names = []
    for k in ([key + sfx] if sfx else []) + [key]:
        names += [f"{k}-v.jpg", f"{k}-p.jpg"] if tall else [f"{k}-p.jpg", f"{k}-v.jpg"]
    for n in names:
        fp = os.path.join(BG_DIR, n)
        if os.path.exists(fp):
            im = Image.open(fp).convert("RGB"); sw, sh = im.size; sc = max(w / sw, h / sh)
            im = im.resize((int(sw * sc + .5), int(sh * sc + .5)), Image.LANCZOS)
            x0 = im.width - w; y0 = 0
            im = np.asarray(im.crop((x0, y0, x0 + w, y0 + h))).astype(np.float32)
            xx = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
            shade = 0.80 - 0.42 * np.clip((xx - .15) / .85, 0, 1)   # darker on the left where the text sits
            return Image.fromarray(np.clip(im * shade, 0, 255).astype(np.uint8))
    return None

def background(p, w=W, h=H):
    ph = photo_bg(CUR_BG["key"], w, h)
    if ph is not None: return ph
    bg, ac, tx, a2 = [np.array(rgb(c), np.float32) for c in PAL[p]]
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    top = bg * 1.25 + 6; bot = bg * .72
    grad = np.clip(top * (1 - yy) + bot * yy, 0, 255)
    sw, sh = w // 8, h // 8
    gx, gy = np.meshgrid(np.linspace(0, 1, sw), np.linspace(0, 1, sh))
    g1 = np.exp(-(((gx - .9) / .45) ** 2 + ((gy - .08) / .22) ** 2))[..., None]
    g2 = np.exp(-(((gx - .05) / .4) ** 2 + ((gy - .7) / .25) ** 2))[..., None]
    glow = cv2.resize((g1 * .16 * ac + g2 * .10 * a2).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    out = np.clip(grad * (1 - 0) + glow - (g1.mean() * 0), 0, 255)
    out = np.clip(grad * (1 - cv2.resize((g1 * .16 + g2 * .10).astype(np.float32)[..., 0], (w, h))[..., None]) + glow, 0, 255)
    return Image.fromarray(out.astype(np.uint8))

def pill(d, xy, text, p, size=40):
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    f = font("bold", size); tw = d.textlength(text, font=f); x, y = xy
    d.rounded_rectangle((x, y, x + tw + size * 1.2, y + size * 1.7), int(size * THEMES[THEME['name']]['pill']), fill=ac)
    d.text((x + size * .6, y + size * .3), text, font=f, fill=bg)
    return int(y + size * 1.7)

def brand_bar(im, p, y=H - 150):
    d = ImageDraw.Draw(im); bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    lg, m = logo(84); im.paste(lg, (70, y), m)
    d.text((176, y + 4), NAMES[p], font=font("bold", 36), fill=tx)
    d.text((176, y + 46), URLS[p], font=font("body", 30), fill=ac)

def screen_img(name):
    return Image.open(os.path.join(SRC, name)).convert("RGB")

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

# ---------- slides: each returns (static base uint8, frame_fn(t, dur) -> uint8) ----------
def slide_hook(s, p):
    im = background(p); d = ImageDraw.Draw(im); bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    y = 520
    if s.get("pill"): y = pill(d, (90, y), s["pill"], p) + 50
    f = fit_font(d, s["head"], "head", s.get("fs", 118), 900, 6)
    y = text_block(d, (90, y), s["head"], f, tx, 900, 1.08) + 40
    if s.get("sub"): text_block(d, (90, y), s["sub"], font("body", 46), ac, 900, 1.3)
    brand_bar(im, p)
    base = np.asarray(im)
    def fr(t, dur):
        z = 1 + 0.035 * (t / dur)
        M = cv2.getRotationMatrix2D((W / 2, H * .45), 0, z)
        return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return fr

def slide_screen(s, p):
    im = background(p); d = ImageDraw.Draw(im); bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    y = 130
    if s.get("pill"): y = pill(d, (70, y), s["pill"], p, 34) + 26
    shot = screen_img(s["img"]); sw, sh = shot.size
    f = fit_font(d, s["head"], "head", s.get("fs", 84 if sw > sh else 76), 940, 3)
    y = text_block(d, (70, y), s["head"], f, tx, 940, 1.08) + 34
    desktop = sw > sh
    top = max(y, 470); bottom = H - 200
    if s.get("sub"):
        bottom -= 120
        text_block(d, (70, H - 300), s["sub"], font("body", 40), ac, 940, 1.25)
    brand_bar(im, p, H - 150)
    if desktop:
        fw = 1000; fh = min(800, bottom - top); fx = 40; fy = top + max(0, (bottom - top - fh) // 2)
    else:
        fw = 860; fh = min(bottom - top, 1350); fx = (W - fw) // 2; fy = top
    d.rounded_rectangle((fx - 10, fy - 10, fx + fw + 10, fy + fh + 10), 34, fill=tuple(int(c * .25) for c in bg))
    base = np.asarray(im).copy()
    mask = (np.asarray(rounded_mask(fw, fh, 26)) > 127)[..., None]
    if desktop:
        big = np.asarray(shot.resize((fw * 2, int(fw * 2 * sh / sw)), Image.LANCZOS))
        fxz, fyz = s.get("focus", [.5, .5]); z1 = s.get("zoom", 1.6); z0 = s.get("z0", 1.0)
    else:
        sc = shot.resize((fw, int(fw * sh / sw)), Image.LANCZOS); arr = np.asarray(sc)
        scroll = max(0, arr.shape[0] - fh); s0, s1 = s.get("scroll", [0, 1])
    def fr(t, dur):
        out = base.copy(); u = min(1, t / dur); e = u * u * (3 - 2 * u)
        if desktop:
            z = z0 + (z1 - z0) * e
            cx = .5 + (fxz - .5) * (.45 + .55 * e); cy = .5 + (fyz - .5) * (.45 + .55 * e)
            bw, bh = big.shape[1], big.shape[0]; ch = bh / z; cw = ch * fw / fh
            if cw > bw: cw = bw; ch = cw * fh / fw
            x0 = min(max(0, cx * bw - cw / 2), bw - cw); y0 = min(max(0, cy * bh - ch / 2), bh - ch)
            M = np.float32([[fw / cw, 0, -x0 * fw / cw], [0, fh / ch, -y0 * fh / ch]])
            win = cv2.warpAffine(big, M, (fw, fh), flags=cv2.INTER_LINEAR)
        else:
            off = int(scroll * (s0 + (s1 - s0) * e)) if scroll else 0
            win = arr[off:off + fh]
            if win.shape[0] < fh: win = np.vstack([win, np.full((fh - win.shape[0], fw, 3), 255, np.uint8)])
        reg = out[fy:fy + fh, fx:fx + fw]
        out[fy:fy + fh, fx:fx + fw] = np.where(mask, win, reg)
        return out
    return fr

def slide_art(s, p):  # full-bleed game/cover art with a headline
    im = background(p); d = ImageDraw.Draw(im); bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    art = screen_img(s["img"]); aw, ah = art.size; fw = 1000; fh = int(fw * ah / aw)
    if fh > 820: fh = 820; fw = int(fh * aw / ah)
    fy = 320; fx = (W - fw) // 2; im.paste(art.resize((fw, fh), Image.LANCZOS), (fx, fy), rounded_mask(fw, fh, 30))
    y = fy + fh + 70
    if s.get("pill"): y = pill(d, (70, y), s["pill"], p, 36) + 30
    f = fit_font(d, s["head"], "head", s.get("fs", 84), 940, 4)
    y = text_block(d, (70, y), s["head"], f, tx, 940, 1.08) + 30
    if s.get("sub"): text_block(d, (70, y), s["sub"], font("body", 42), ac, 940, 1.3)
    brand_bar(im, p)
    base = np.asarray(im)
    def fr(t, dur):
        z = 1 + 0.03 * (t / dur)
        M = cv2.getRotationMatrix2D((fx + fw / 2, fy + fh / 2), 0, z)
        return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return fr

def slide_list(s, p):  # numbered points appear one by one
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    im = background(p); d = ImageDraw.Draw(im); y = 260
    if s.get("pill"): y = pill(d, (80, y), s["pill"], p) + 40
    f = fit_font(d, s["head"], "head", s.get("fs", 88), 920, 3)
    y = text_block(d, (80, y), s["head"], f, tx, 920, 1.08) + 50
    brand_bar(im, p)
    frames = [np.asarray(im).copy()]
    fi = font("semi", s.get("ifs", 50))
    for i, it in enumerate(s["items"]):
        d.ellipse((80, y + 2, 150, y + 72), fill=ac); n = str(i + 1)
        d.text((115 - d.textlength(n, font=font("head", 44)) / 2, y + 9), n, font=font("head", 44), fill=bg)
        y = max(text_block(d, (180, y + 6), it, fi, tx, 820, 1.18), y + 80) + 34
        frames.append(np.asarray(im).copy())
    def fr(t, dur):
        k = min(len(frames) - 1, int(t / (dur * .85 / (len(frames) - 1)) + 1)) if len(frames) > 1 else 0
        return frames[k]
    return fr

def slide_end(s, p):
    k = CUR_BG["key"]
    for ek in [CUR_BG.get("season"), "end"]:
        if ek and (os.path.exists(os.path.join(BG_DIR, ek + "-v.jpg")) or os.path.exists(os.path.join(BG_DIR, ek + CUR_BG.get("set", "") + "-v.jpg"))):
            CUR_BG["key"] = ek; break
    im = background(p); CUR_BG["key"] = k; d = ImageDraw.Draw(im); bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    lg, m = logo(260); im.paste(lg, ((W - 260) // 2, 420), m)
    y = 740
    y = text_block(d, (80, y), s.get("head", NAMES[p]), fit_font(d, s.get("head", NAMES[p]), "head", 92, 920, 3), tx, 920, 1.08, "center") + 40
    url = s.get("url", URLS[p]); sz = 64
    while d.textlength(url, font=font("bold", sz)) > 880 and sz > 30: sz -= 2
    fu = font("bold", sz)
    tw = d.textlength(url, font=fu); bx = (W - tw) / 2 - 40
    d.rounded_rectangle((bx, y, bx + tw + 80, y + fu.size * 1.7), 40, fill=ac)
    d.text((bx + 40, y + fu.size * .3), url, font=fu, fill=bg); y += fu.size * 1.7 + 50
    text_block(d, (80, y), s.get("line", "Libre · Walang sign-up · Walang password"), font("semi", 44), tx, 920, 1.3, "center")
    if s.get("note"): text_block(d, (80, H - 300), s["note"], font("body", 38), ac, 920, 1.3, "center")
    base = np.asarray(im)
    return lambda t, dur: base

KINDS = {"hook": slide_hook, "screen": slide_screen, "art": slide_art, "list": slide_list, "end": slide_end}

def render_reel(post, out, music_offset=0):
    p = post["strand"]; slides = post["slides"]
    fns = [(KINDS[s["t"]](s, p), float(s.get("dur", 3.2))) for s in slides]
    starts, t = [], 0
    for _, dur in fns: starts.append(t); t += dur
    total = t; n = int(round(total * FPS))
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if os.path.exists(MUSIC):
        args += ["-ss", str(music_offset), "-stream_loop", "-1", "-i", MUSIC,
                 "-af", f"atrim=0:{total:.2f},asetpts=PTS-STARTPTS,volume=0.8,afade=t=in:d=0.6,afade=t=out:st={total - 1.8:.2f}:d=1.8"]
    args += ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out]
    pr = subprocess.Popen(args, stdin=subprocess.PIPE)
    for k in range(n):
        T = k / FPS; i = max(j for j in range(len(starts)) if starts[j] <= T)
        fn, dur = fns[i]; lt = T - starts[i]; fr = fn(lt, dur)
        if i + 1 < len(fns) and dur - lt < FADE:
            a = 1 - (dur - lt) / FADE; nf = fns[i + 1][0](0, fns[i + 1][1])
            fr = cv2.addWeighted(fr, 1 - a, nf, a, 0)
        pr.stdin.write(np.ascontiguousarray(fr).tobytes())
    pr.stdin.close(); pr.wait()
    # poster for the kit page
    fn, dur = fns[0]; Image.fromarray(fn(dur * .5, dur)).resize((360, 640), Image.LANCZOS).save(out[:-4] + "-poster.jpg", quality=80)
    print("reel", out, f"{total:.1f}s")

def render_image(post, out):
    p = post["strand"]; s = post["layout"]; w, h = 1080, 1350
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    im = background(p, w, h); d = ImageDraw.Draw(im); y = 70
    if s.get("pill"): y = pill(d, (70, y), s["pill"], p, 32) + 24
    f = fit_font(d, s["head"], "head", s.get("fs", 74), 940, 3)
    y = text_block(d, (70, y), s["head"], f, tx, 940, 1.06) + 20
    if s.get("sub"): y = text_block(d, (70, y), s["sub"], font("body", 34), ac, 940, 1.28) + 24
    if s.get("items"):
        fi = font("semi", s.get("ifs", 38))
        for i, it in enumerate(s["items"]):
            d.ellipse((70, y, 124, y + 54), fill=ac); n = str(i + 1)
            d.text((97 - d.textlength(n, font=font("head", 32)) / 2, y + 7), n, font=font("head", 32), fill=bg)
            y = max(text_block(d, (144, y + 6), it, fi, tx, 860, 1.15), y + 60) + 18
        y += 10
    if s.get("img"):
        shot = screen_img(s["img"]); sw, sh = shot.size
        avail = h - 150 - y - 20
        if s.get("crop"): cx0, cy0, cx1, cy1 = s["crop"]; shot = shot.crop((int(cx0 * sw), int(cy0 * sh), int(cx1 * sw), int(cy1 * sh))); sw, sh = shot.size
        fw = 940; fh = int(fw * sh / sw)
        if fh > avail: fh = int(avail); shot = shot.crop((0, 0, sw, int(sw * fh / fw)))
        im.paste(shot.resize((fw, fh), Image.LANCZOS), (70, int(y)), rounded_mask(fw, fh, 24))
    lg, m = logo(72); im.paste(lg, (70, h - 112), m)
    d.text((160, h - 108), NAMES[p], font=font("bold", 32), fill=tx)
    d.text((160, h - 68), s.get("url", URLS[p]), font=font("body", 28), fill=ac)
    im.save(out, quality=90)
    im.resize((360, 450), Image.LANCZOS).save(out[:-4] + "-poster.jpg", quality=80)
    print("image", out)

def render_carousel(post, outdir):
    """A swipeable Gabay carousel: post["cards"] = [{t: cover|point|end, ...}], 1080x1350 each.
    Writes <id>-1.jpg ... <id>-N.jpg, <id>.zip (all slides) and <id>-poster.jpg."""
    import zipfile
    p = post["strand"]; w, h = 1080, 1350; cards = post["cards"]; n = len(cards); files = []
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    for i, c in enumerate(cards):
        im = background(p, w, h); d = ImageDraw.Draw(im); t = c.get("t", "point")
        if t == "cover":
            y = 210
            y = pill(d, (80, y), c.get("pill", "GABAY"), p, 40) + 50
            f = fit_font(d, c["head"], "head", c.get("fs", 128), 920, 6)
            y = text_block(d, (80, y), c["head"], f, tx, 920, 1.04) + 44
            if c.get("sub"): y = text_block(d, (80, y), c["sub"], font("body", 50), ac, 900, 1.3) + 36
            if c.get("img"):
                shot = screen_img(c["img"]); sw, sh = shot.size
                if c.get("crop"): x0, y0, x1, y1 = c["crop"]; shot = shot.crop((int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh))); sw, sh = shot.size
                fw = 920; fh = min(int(fw * sh / sw), h - 190 - y)
                if fh > 120:
                    shot = shot.crop((0, 0, sw, int(sw * fh / fw)))
                    im.paste(shot.resize((fw, fh), Image.LANCZOS), (80, int(y)), rounded_mask(fw, fh, 24))
        elif t == "end":
            lg, m = logo(200); im.paste(lg, ((w - 200) // 2, 190), m)
            y = 440
            y = text_block(d, (80, y), c.get("head", "Basahin ang buong gabay"), fit_font(d, c.get("head", "Basahin ang buong gabay"), "head", 76, 920, 3), tx, 920, 1.08, "center") + 36
            url = c.get("url", URLS[p]); sz = 52
            while d.textlength(url, font=font("bold", sz)) > 880 and sz > 26: sz -= 2
            fu = font("bold", sz); tw = d.textlength(url, font=fu); bx = (w - tw) / 2 - 36
            d.rounded_rectangle((bx, y, bx + tw + 72, y + fu.size * 1.7), int(fu.size * .85 * THEMES[THEME['name']]['pill']), fill=ac)
            d.text((bx + 36, y + fu.size * .3), url, font=fu, fill=bg); y += fu.size * 1.7 + 50
            y = text_block(d, (80, y), c.get("line", "I-save at i-share sa pamilya at kaibigan."), font("semi", 42), tx, 920, 1.3, "center") + 16
            text_block(d, (80, y), "Libre, walang sign-up, para sa Pilipino.", font("body", 36), ac, 920, 1.3, "center")
        else:
            def draw_point(dd, k):
                y = 150
                if c.get("num"):
                    nf = font("head", int(170 * k)); dd.text((76, y - 30), str(c["num"]), font=nf, fill=ac); y += int(190 * k)
                if c.get("label"): y = pill(dd, (80, y), c["label"], p, 36) + 40
                f = fit_font(dd, c["head"], "head", int(c.get("fs", 92) * k), 920, 4)
                y = text_block(dd, (80, y), c["head"], f, tx, 920, 1.06) + 40
                bs = int(c.get("bfs", 48) * k)
                for para in c.get("body", []):
                    if para.startswith("- "):
                        dd.ellipse((84, y + bs * .45, 104, y + bs * .45 + 20), fill=ac)
                        y = text_block(dd, (128, y), para[2:], font("body", bs), tx, 872, 1.28) + 18
                    else:
                        y = text_block(dd, (80, y), para, font("body", bs), tx, 920, 1.28) + 26
                if c.get("big"):
                    y += 10; bf = fit_font(dd, c["big"], "head", int(96 * k), 920, 3)
                    y = text_block(dd, (80, y), c["big"], bf, ac, 920, 1.08) + 20
                return y
            k = 1.0
            while k > 0.6:  # shrink until the card clears the footer
                scratch = ImageDraw.Draw(Image.new("RGB", (w, h)))
                if draw_point(scratch, k) <= h - (300 if c.get("note") else 170): break
                k -= 0.06
            draw_point(d, k)
            if c.get("note"): text_block(d, (80, h - 260), c["note"], font("body", 32), ac, 920, 1.3)
        # footer: brand, page count, swipe hint
        lg, m = logo(64); im.paste(lg, (80, h - 110), m)
        d.text((160, h - 106), NAMES[p], font=font("bold", 30), fill=tx)
        d.text((160, h - 70), post.get("pillar", "Gabay") + " · " + post.get("topic", "Para sa Pilipino"), font=font("body", 26), fill=ac)
        pg = f"{i + 1}/{n}" + ("  Swipe \u00bb" if i < n - 1 else "")
        fp = font("bold", 30); d.text((w - 80 - d.textlength(pg, font=fp), h - 92), pg, font=fp, fill=tx)
        fn = os.path.join(outdir, f"{post['id']}-{i + 1}.jpg"); im.save(fn, quality=90); files.append(fn)
        if i == 0: im.resize((360, 450), Image.LANCZOS).save(os.path.join(outdir, post["id"] + "-poster.jpg"), quality=80)
    with zipfile.ZipFile(os.path.join(outdir, post["id"] + ".zip"), "w", zipfile.ZIP_STORED) as z:
        for f in files: z.write(f, f"dunong-{post['date']}-{os.path.basename(f)}")
    print("carousel", post["id"], n, "slides")

def main():
    spec_path = sys.argv[1]; only = set(sys.argv[2:])
    spec = json.load(open(spec_path, encoding="utf-8"))
    outdir = os.path.join(ROOT, "kit", "media", spec["id"]); os.makedirs(outdir, exist_ok=True)
    for i, post in enumerate(spec["posts"]):
        if only and post["id"] not in only: continue
        se = season_for(post["date"])
        THEME["name"] = post.get("fonts", spec.get("fonts", se["fonts"]))
        CUR_BG["set"] = se["set"]; CUR_BG["season"] = se["season"]
        seasonal = post.get("seasonal") and se["season"] and any(
            os.path.exists(os.path.join(BG_DIR, f"{se['season']}-{t}.jpg")) for t in "vp")
        CUR_BG["key"] = se["season"] if seasonal else post.get("bg", post["strand"])
        if post["kind"] == "reel":
            render_reel(post, os.path.join(outdir, post["id"] + ".mp4"), music_offset=(i * 17) % 120)
        elif post["kind"] == "image":
            render_image(post, os.path.join(outdir, post["id"] + ".jpg"))
        elif post["kind"] == "carousel":
            render_carousel(post, outdir)

if __name__ == "__main__":
    main()
