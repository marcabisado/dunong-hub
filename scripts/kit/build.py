"""Build one week of the Dunong posting kit: MP4 reels and JPG image posts from a week spec.

Usage:  python3 scripts/kit/build.py kit/weeks/2026-12-17.json [post-id ...]

The spec lists posts; each reel has slides, each image has a layout. Screens come from
kit/src/ (real screenshots of the Dunong sites). Output goes to kit/media/<week id>/.
Reels: 1080x1920, 30 fps, H.264 + AAC, music from scripts/kit/music.mp3.
"""
import json, os, sys, subprocess, math, re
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
    "fun":       {"head": "bricolage-grotesque-latin-800-normal.woff", "bold": "bricolage-grotesque-latin-700-normal.woff",
                  "semi": "dm-sans-latin-600-normal.woff", "body": "dm-sans-latin-500-normal.woff",
                  "bodyb": "dm-sans-latin-700-normal.woff", "pill": 1.0},
    "pop":       {"head": "unbounded-latin-700-normal.woff", "bold": "unbounded-latin-600-normal.woff",
                  "semi": "dm-sans-latin-600-normal.woff", "body": "dm-sans-latin-500-normal.woff",
                  "bodyb": "dm-sans-latin-700-normal.woff", "pill": 1.0},
    "warm":      {"head": "bricolage-grotesque-latin-800-normal.woff", "bold": "bricolage-grotesque-latin-700-normal.woff",
                  "semi": "dm-sans-latin-600-normal.woff", "body": "dm-sans-latin-500-normal.woff",
                  "bodyb": "dm-sans-latin-700-normal.woff", "pill": 1.0},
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

# ---------- Dunong masthead: the same lockup on top of every reel frame, image and carousel slide ----------
# Owner's rule (Dec 22): people must recognize DUNONG first, before the product, guide or tool.
MAST_NAVY = (19, 41, 75)
_mast = {}

def mast_img(p, scale=1.0):
    """White pill: Dunong logo + DUNONG wordmark (fixed brand font) + the strand (e.g. Laro) after a divider."""
    key = (p, scale)
    if key in _mast: return _mast[key]
    ls = int(72 * scale); fw = ImageFont.truetype(os.path.join(FONTS, "outfit-latin-800-normal.woff"), int(50 * scale))
    fs = ImageFont.truetype(os.path.join(FONTS, "outfit-latin-600-normal.woff"), int(38 * scale))
    sub = NAMES[p][7:] if NAMES[p].startswith("Dunong ") else ("" if p == "dunong" else NAMES[p])
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    pad = int(16 * scale); gap = int(16 * scale)
    w1 = tmp.textlength("Dunong", font=fw); w2 = tmp.textlength(sub, font=fs) if sub else 0
    w = int(pad + ls + gap + w1 + (gap * 2 + 3 * scale + w2 if sub else 0) + pad * 1.6); h = ls + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 245))
    lg, m = logo(ls); im.paste(lg, (pad, pad), m)
    x = pad + ls + gap; d.text((x, h / 2), "Dunong", font=fw, fill=MAST_NAVY, anchor="lm"); x += w1
    if sub:
        x += gap; d.rectangle((x, h * .28, x + 3 * scale, h * .72), fill=(200, 205, 215)); x += 3 * scale + gap
        d.text((x, h / 2), sub, font=fs, fill=(70, 90, 120), anchor="lm")
    _mast[key] = im; return im

def mast_paste(im, p, x=60, y=50, scale=0.9):
    m = mast_img(p, scale); im.paste(m, (x, y), m); return y + m.height

MAST_Y = 150      # reels: below the app's top bar
CONTENT_TOP = 300 # reels: no slide content above this line

def mast_overlay(p):
    """Numpy alpha layer for reels: returns fn(frame) -> frame with the masthead."""
    m = np.asarray(mast_img(p, 1.15)).astype(np.float32); a = m[..., 3:4] / 255.0; rgbm = m[..., :3]
    h, w = m.shape[:2]; x, y = 60, MAST_Y
    def apply(fr):
        fr = np.array(fr, copy=True); reg = fr[y:y + h, x:x + w].astype(np.float32)
        fr[y:y + h, x:x + w] = (reg * (1 - a) + rgbm * a).astype(np.uint8); return fr
    return apply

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
    y = CONTENT_TOP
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
    im = background(p); d = ImageDraw.Draw(im); y = CONTENT_TOP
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

# ---------- "fun" style (post["style"] == "fun"): bright, bold, stickers, pop-in cards ----------
import fun as F
FUNC = {"name": "pink"}

def _fp():
    a, b, blob, ink, mk = F.FUN[FUNC["name"]]; return rgb(ink), rgb(mk), ink

def fun_brand(im, p, y=H - 150):
    d = ImageDraw.Draw(im); ink, mk, inkh = _fp()
    lg, m = logo(84); im.paste(lg, (70, y), m)
    d.text((178, y + 6), NAMES[p], font=font("bold", 38), fill=ink); d.text((176, y + 4), NAMES[p], font=font("bold", 38), fill=(255, 255, 255))
    d.text((176, y + 50), URLS[p], font=font("bodyb", 30), fill=(255, 255, 255))

def fun_bg(w=W, h=H, seed=0):
    return F.background(FUNC["name"], w, h, seed)

def fun_hook(s, p):
    ink, mk, inkh = _fp(); im = fun_bg(seed=1); d = ImageDraw.Draw(im)
    f = F.fit(d, s["head"], font, "head", s.get("fs", 132), 930, 6)
    lines_h = len(F.layout(d, s["head"], f, 930)) * f.size * 1.08
    y0 = int(max(380, (H - lines_h) / 2 - 120))
    st = F.sticker(s["pill"], font("bold", 40), inkh) if s.get("pill") else None
    base = im.copy(); dd = ImageDraw.Draw(base)
    y = F.draw_head(dd, (75, y0), s["head"], f, 930, ink, mk) + 30
    if s.get("sub"):
        fs = font("bodyb", 50); dd.text((78, y + 3), s["sub"], font=fs, fill=ink); dd.text((75, y), s["sub"], font=fs, fill=(255, 255, 255))
    fun_brand(base, p)
    arr = np.asarray(base)
    def fr(t, dur):
        out = arr
        if st is not None:
            u = min(1, t / .45); sc = .6 + .4 * F.ease_back(u) if u < 1 else 1
            out = F.overlay(out, st, 75 + st.width / 2, y0 - 70, sc)
        return out
    return fr

def fun_art(s, p):
    ink, mk, inkh = _fp(); im = fun_bg(seed=2); d = ImageDraw.Draw(im)
    art = screen_img(s["img"]); card = F.polaroid(art, s.get("aw", 940 if art.size[0] > art.size[1] * 1.2 else 780), s.get("tilt", -4), inkh)
    if card.height > 980: card = card.resize((int(card.width * 980 / card.height), 980), Image.LANCZOS)
    f = F.fit(d, s["head"], font, "head", s.get("fs", 104), 930, 4)
    tot = card.height + 30 + F.head_height(d, s["head"], f, 930) + (len(wrap(d, s["sub"], font("bodyb", 42), 930)) * 53 + 16 if s.get("sub") else 0)
    top = max(CONTENT_TOP, int((H - 190 - tot) / 2))
    cy = top + card.height / 2
    y = int(top + card.height + 30)
    y = F.draw_head(d, (75, y), s["head"], f, 930, ink, mk) + 16
    if s.get("sub"):
        fs = font("bodyb", 42)
        for ln in wrap(d, s["sub"], fs, 930):
            d.text((78, y + 3), ln, font=fs, fill=ink); d.text((75, y), ln, font=fs, fill=(255, 255, 255)); y += int(fs.size * 1.25)
    fun_brand(im, p)
    st = F.sticker(s["pill"], font("bold", 38), inkh, angle=6) if s.get("pill") else None
    arr = np.asarray(im)
    def fr(t, dur):
        u = min(1, t / .5); sc = (.7 + .3 * F.ease_back(u)) * (1 + .02 * t / dur)
        out = F.overlay(arr, card, W / 2, cy, sc)
        if st is not None:
            v = min(1, max(0, (t - .25) / .4)); out = F.overlay(out, st, W - 90 - st.width / 2, top + 20, (.6 + .4 * F.ease_back(v)) if v > 0 else 0.01)
        return out
    return fr

def fun_screen(s, p):
    ink, mk, inkh = _fp(); im = fun_bg(seed=3); d = ImageDraw.Draw(im)
    f = F.fit(d, s["head"], font, "head", s.get("fs", 92), 930, 3)
    shot0 = screen_img(s["img"]); est_h = (int(940 * shot0.size[1] / shot0.size[0] / s.get("zoom", 1.3) * s.get("zoom", 1.3)) if shot0.size[0] > shot0.size[1] else 1150)
    tot = (80 if s.get("pill") else 0) + F.head_height(d, s["head"], f, 930) + 76 + min(est_h, 1150)
    y = max(CONTENT_TOP, int((H - 190 - tot) / 2))
    if s.get("pill"):
        st = F.sticker(s["pill"], font("bold", 36), inkh); im.paste(st, (70, y), st); y += st.height + 20
    y = F.draw_head(d, (75, y), s["head"], f, 930, ink, mk) + 36
    shot = screen_img(s["img"]); sw, sh = shot.size
    desk = sw > sh
    if desk:
        fz = s.get("focus", [.5, .5]); zz = s.get("zoom", 1.3)
        cw, ch = sw / zz, sh / zz; cx0 = min(max(0, fz[0] * sw - cw / 2), sw - cw); cy0 = min(max(0, fz[1] * sh - ch / 2), sh - ch)
        shot = shot.crop((int(cx0), int(cy0), int(cx0 + cw), int(cy0 + ch))); sw, sh = shot.size
    fw = 940 if desk else 820; fh = min(H - 230 - y, 1300, int(fw * sh / sw) if desk else 1300); fx = (W - fw) // 2; fy = y + (40 if desk else 0)
    d.rounded_rectangle((fx - 8 + 12, fy - 8 + 12, fx + fw + 8 + 12, fy + fh + 8 + 12), 40, fill=ink)
    d.rounded_rectangle((fx - 8, fy - 8, fx + fw + 8, fy + fh + 8), 40, fill=(255, 255, 255), outline=ink, width=5)
    fun_brand(im, p)
    sc = np.asarray(shot.resize((fw, int(fw * sh / sw)), Image.LANCZOS)); scroll = max(0, sc.shape[0] - fh)
    s0, s1 = s.get("scroll", [0, .3]); mask = (np.asarray(rounded_mask(fw, fh, 30)) > 127)[..., None]
    base = np.asarray(im)
    def fr(t, dur):
        u = min(1, t / dur); e = u * u * (3 - 2 * u); off = int(scroll * (s0 + (s1 - s0) * e))
        win = sc[off:off + fh]
        if win.shape[0] < fh: win = np.vstack([win, np.full((fh - win.shape[0], fw, 3), 255, np.uint8)])
        out = base.copy(); out[fy:fy + fh, fx:fx + fw] = np.where(mask, win, out[fy:fy + fh, fx:fx + fw]); return out
    return fr

def fun_end(s, p):
    ink, mk, inkh = _fp(); im = fun_bg(seed=4); d = ImageDraw.Draw(im)
    lg, m = logo(240); d.rounded_rectangle(((W - 240) // 2 + 12, 412, (W + 240) // 2 + 12, 652), 60, fill=ink); im.paste(lg, ((W - 240) // 2, 400), m)
    y = 720
    f = F.fit(d, s.get("head", NAMES[p]), font, "head", 110, 930, 2)
    y = F.draw_head(d, (75, y), s.get("head", NAMES[p]), f, 930, ink, mk, align="center") + 30
    st = F.sticker(s.get("url", URLS[p]), font("bold", 52), inkh, fill=rgb(F.FUN[FUNC["name"]][4]), angle=-3)
    im.paste(st, ((W - st.width) // 2, y), st); y += st.height + 40
    fl = font("bodyb", 44)
    for ln in wrap(d, s.get("line", "Libre, walang sign-up, para sa Pilipino."), fl, 930):
        tw = d.textlength(ln, font=fl); d.text(((W - tw) / 2 + 3, y + 3), ln, font=fl, fill=ink); d.text(((W - tw) / 2, y), ln, font=fl, fill=(255, 255, 255)); y += 56
    base = np.asarray(im); return lambda t, dur: base

def fun_list(s, p):
    ink, mk, inkh = _fp(); im = fun_bg(seed=6); d = ImageDraw.Draw(im)
    f0 = F.fit(d, s["head"], font, "head", s.get("fs", 100), 930, 3); fi0 = font("bodyb", s.get("ifs", 50))
    tot = (80 if s.get("pill") else 0) + F.head_height(d, s["head"], f0, 930) + 40 + sum(max(len(wrap(d, it, fi0, 800)) * int(fi0.size * 1.22), 80) + 30 for it in s["items"])
    y = max(CONTENT_TOP, int((H - 190 - tot) / 2))
    if s.get("pill"):
        st = F.sticker(s["pill"], font("bold", 38), inkh); im.paste(st, (70, y), st); y += st.height + 20
    f = F.fit(d, s["head"], font, "head", s.get("fs", 100), 930, 3)
    y = F.draw_head(d, (75, y), s["head"], f, 930, ink, mk) + 40
    fun_brand(im, p); frames = [np.asarray(im).copy()]
    fi = font("bodyb", s.get("ifs", 50))
    for i, it in enumerate(s["items"]):
        num = F.sticker(str(i + 1), font("head", 44), inkh, fill=rgb(F.FUN[FUNC["name"]][4]), angle=(-6 if i % 2 else 5))
        im.paste(num, (66, int(y - 6)), num); yy = y
        for ln in wrap(d, it, fi, 800):
            d.text((193, yy + 3), ln, font=fi, fill=ink); d.text((190, yy), ln, font=fi, fill=(255, 255, 255)); yy += int(fi.size * 1.22)
        y = max(yy, y + num.height) + 30; frames.append(np.asarray(im).copy())
    def fr(t, dur):
        k = min(len(frames) - 1, int(t / (dur * .85 / (len(frames) - 1)) + 1)) if len(frames) > 1 else 0
        return frames[k]
    return fr

FUN_KINDS = {"quiz": None, "hook": fun_hook, "art": fun_art, "screen": fun_screen, "end": fun_end, "list": fun_list}

def fun_image(post, out):
    p = post["strand"]; s = post["layout"]; w, h = 1080, 1350; ink, mk, inkh = _fp()
    im = fun_bg(w, h, seed=5); d = ImageDraw.Draw(im); y = mast_paste(im, p) + 30
    if s.get("pill"):
        st = F.sticker(s["pill"], font("bold", 34), inkh); im.paste(st, (60, y), st); y += st.height + 10
    f = F.fit(d, s["head"], font, "head", s.get("fs", 92), 950, 3)
    y = F.draw_head(d, (65, y), s["head"], f, 950, ink, mk) + 10
    if s.get("sub"):
        fs = font("bodyb", 34)
        for ln in wrap(d, s["sub"], fs, 950):
            d.text((67, y + 2), ln, font=fs, fill=ink); d.text((65, y), ln, font=fs, fill=(255, 255, 255)); y += 44
    if s.get("img"):
        shot = screen_img(s["img"]); sw, sh = shot.size
        if s.get("crop"): x0, y0, x1, y1 = s["crop"]; shot = shot.crop((int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh)))
        avail = h - 150 - y - 30
        card = F.polaroid(shot, 640, s.get("tilt", -4), inkh)
        if card.height > avail: card = card.resize((int(card.width * avail / card.height), avail), Image.LANCZOS)
        im.paste(card, ((w - card.width) // 2, y + 10), card)
    lg, m = logo(72); im.paste(lg, (60, h - 112), m)
    d.text((152, h - 106), NAMES[p], font=font("bold", 32), fill=(255, 255, 255)); d.text((152, h - 66), s.get("url", URLS[p]), font=font("bodyb", 28), fill=(255, 255, 255))
    im.save(out, quality=90); im.resize((360, 450), Image.LANCZOS).save(out[:-4] + "-poster.jpg", quality=80)
    print("image (fun)", out)

def quiz_canvas(s, p, w=1080, h=1350, reel=False, seed=None, y0=None, measure=None):
    """Bible challenge card: question with A-D choices; with s["reveal"] the right answer is marked.
    s["big"] shows a big answer name instead of choices (for Sino Ako? answers). Fun style.
    reel=True lays it out bigger for a 1080x1920 reel slide (brand row at the bottom)."""
    ink, mk, inkh = _fp(); R = 1.35 if reel else 1.0
    im = fun_bg(w, h, seed=seed if seed is not None else (7 if s.get("reveal") else 8)); d = ImageDraw.Draw(im); y = (y0 if y0 is not None else 230) if reel else mast_paste(im, p) + 30
    foot = 250 if reel else 140
    st = F.sticker(s.get("pill", "BIBLE CHALLENGE"), font("bold", int(36 * R)), inkh); im.paste(st, (60, y), st); y += st.height + 20
    cta = F.sticker(s.get("cta", "I-comment ang sagot mo!"), font("bold", int(38 * R)), inkh, fill=rgb(F.FUN[FUNC["name"]][4]), angle=-3)
    bottom = h - foot - cta.height - (int(56 * R) if s.get("reveal") and s.get("ref") else 0)
    choices = s.get("choices", []) if not s.get("big") else []
    step = int((118 if len(choices) > 2 else 140) * R)
    f = F.fit(d, s["head"], font, "head", s.get("fs", 84) if not reel else s.get("rfs", 100), 950, 4)
    while f.size > 56 and y + F.head_height(d, s["head"], f, 950) + 24 + step * len(choices) > bottom:
        f = font("head", f.size - 4)
    y = F.draw_head(d, (65, y), s["head"], f, 950, ink, mk) + 24
    fc = font("bold", int(42 * R)); green = (52, 199, 120)
    if s.get("survey"):
        rows = s["survey"]; rh = min(104, int((bottom - y - 10) / len(rows)))
        for i, (ans, pts) in enumerate(rows):
            box = (65, y, w - 65, y + rh - 14)
            d.rounded_rectangle((box[0] + 6, box[1] + 6, box[2] + 6, box[3] + 6), 22, fill=ink)
            d.rounded_rectangle(box, 22, fill=(24, 20, 64), outline=ink, width=4)
            cy = (box[1] + box[3]) / 2; fr = font("bold", min(40, int(rh * .42)))
            d.ellipse((84, cy - 26, 136, cy + 26), fill=rgb(F.FUN[FUNC["name"]][4])); n = str(i + 1)
            d.text((110 - d.textlength(n, font=font("head", 32)) / 2, cy - 21), n, font=font("head", 32), fill=ink)
            if s.get("reveal"):
                d.text((160, cy - fr.size * .62), ans, font=fr, fill=(255, 255, 255))
                pt = str(pts); pw = d.textlength(pt, font=font("head", 40))
                d.rounded_rectangle((w - 85 - pw - 40, cy - 30, w - 85, cy + 30), 16, fill=rgb(F.FUN[FUNC["name"]][4]))
                d.text((w - 85 - pw - 20, cy - 24), pt, font=font("head", 40), fill=ink)
            else:
                d.text((160, cy - fr.size * .62), "? ? ?", font=fr, fill=(150, 150, 200))
            y += rh
    for i, ch in enumerate(choices):
        right = s.get("reveal") and i == s.get("answer"); dim = s.get("reveal") and not right
        box = (65, y, w - 65, y + step - 22)
        d.rounded_rectangle((box[0] + 7, box[1] + 7, box[2] + 7, box[3] + 7), 28, fill=ink)
        d.rounded_rectangle(box, 28, fill=green if right else ((232, 232, 242) if dim else (255, 255, 255)), outline=ink, width=4)
        cy = (box[1] + box[3]) / 2; tx = 95
        if len(choices) > 2:
            L = "ABCD"[i]; d.ellipse((88, cy - 30, 148, cy + 30), fill=ink)
            lw = d.textlength(L, font=font("head", 38)); d.text((118 - lw / 2, cy - 25), L, font=font("head", 38), fill=(255, 255, 255)); tx = 170
        d.text((tx, cy - fc.size * .62), ch, font=fc, fill=ink if not dim else (130, 130, 150))
        y += step
    if s.get("clues"):
        fcl = font("bodyb", int(30 * R))
        for i, cl in enumerate(s["clues"]):
            num = F.sticker(str(i + 1), font("head", 28), inkh, fill=rgb(F.FUN[FUNC["name"]][4]), angle=0)
            im.paste(num, (62, int(y)), num); yy = y + 6
            for ln in wrap(d, cl, fcl, 860):
                d.text((142, yy + 2), ln, font=fcl, fill=ink); d.text((140, yy), ln, font=fcl, fill=(255, 255, 255)); yy += int(38 * R)
            y = max(yy, y + num.height) + 12
    if s.get("big"):
        bsz = int((110 if not s.get("clues") else 84) * R)
        big = F.sticker(s["big"], font("head", bsz), inkh, fill=(255, 255, 255), angle=-4)
        lim = h - foot - cta.height - (70 if s.get("ref") else 10)
        while s.get("clues") and y + 16 + big.height > lim and bsz > 50:
            bsz -= 8; big = F.sticker(s["big"], font("head", bsz), inkh, fill=(255, 255, 255), angle=-4)
        y = max(y + 20, (bottom - big.height) // 2 + 80) if not s.get("clues") else y + 10; im.paste(big, ((w - big.width) // 2, int(y)), big); y += big.height + 20
        if s.get("recap"):
            fr = font("bodyb", 34)
            for ln in wrap(d, s["recap"], fr, 900):
                tw = d.textlength(ln, font=fr); d.text(((w - tw) / 2 + 2, y + 2), ln, font=fr, fill=ink); d.text(((w - tw) / 2, y), ln, font=fr, fill=(255, 255, 255)); y += 44
    yb = h - foot - cta.height
    if reel:  # in a reel the call-to-action sits right under the content; the block is centred by the caller
        yb = int(y + 30 + (int(56 * R) + 16 if s.get("reveal") and s.get("ref") else 0))
        if measure is not None: measure.append(yb + cta.height)
    if s.get("reveal") and s.get("ref"):
        fr = font("bodyb", int(38 * R)); ref = "Basahin: " + s["ref"]; tw = d.textlength(ref, font=fr)
        d.text(((w - tw) / 2 + 3, yb - 52 + 3), ref, font=fr, fill=ink); d.text(((w - tw) / 2, yb - 52), ref, font=fr, fill=(255, 255, 255))
    im.paste(cta, ((w - cta.width) // 2, yb), cta)
    if reel:
        fun_brand(im, p)
    else:
        lg, m = logo(72); im.paste(lg, (60, h - 112), m)
        d.text((152, h - 106), NAMES[p], font=font("bold", 32), fill=(255, 255, 255)); d.text((152, h - 66), s.get("url", URLS[p]), font=font("bodyb", 28), fill=(255, 255, 255))
    return im

def fun_quiz(post, out):
    im = quiz_canvas(post["layout"], post["strand"])
    im.save(out, quality=90); im.resize((360, 450), Image.LANCZOS).save(out[:-4] + "-poster.jpg", quality=80)
    print("quiz image", out)

def quiz_reel(s, p, seed):
    m = []; quiz_canvas(s, p, W, H, reel=True, seed=seed, y0=0, measure=m)
    top = max(CONTENT_TOP + 40, int((H - 190 - m[0]) / 2))
    return quiz_canvas(s, p, W, H, reel=True, seed=seed, y0=top), top

def fun_quizslide(s, p):
    """Reel slide with the quiz card. "reveal": true -> shows the question first, then flips the right answer
    green at reveal_at seconds with a pop. "timer": true -> a shrinking countdown bar under the pill."""
    ink, mk, inkh = _fp()
    if s.get("reveal"):
        q = dict(s); q["reveal"] = False; q["pill"] = s.get("qpill", "ANG TANONG"); q["cta"] = s.get("qcta", "Ano ang sagot mo?")
        if s.get("big"): q.pop("big", None); q["clues"] = s.get("clues")
        m = []; quiz_canvas(s, p, W, H, reel=True, seed=7, y0=0, measure=m); top = max(CONTENT_TOP + 40, int((H - 190 - m[0]) / 2))
        A = np.asarray(quiz_canvas(q, p, W, H, reel=True, seed=7, y0=top)); B = np.asarray(quiz_canvas(s, p, W, H, reel=True, seed=7, y0=top))
        at = float(s.get("reveal_at", 2.2))
        bc = np.array(rgb(F.FUN[FUNC["name"]][4]), np.uint8); by, bh = max(60, top - 60), 26
        def fr(t, dur):
            if t < at:
                if not s.get("timer"): return A
                out = A.copy(); x1 = 60 + int((W - 120) * max(0, 1 - t / at))   # countdown to the reveal
                out[by:by + bh, 60:W - 60] = (out[by:by + bh, 60:W - 60] * .55).astype(np.uint8); out[by:by + bh, 60:x1] = bc
                return out
            u = min(1, (t - at) / .25)
            return cv2.addWeighted(A, 1 - u, B, u, 0) if u < 1 else B
        return fr
    im, top = quiz_reel(s, p, 8); base = np.asarray(im)
    if not s.get("timer"): return lambda t, dur: base
    col = np.array(rgb(F.FUN[FUNC["name"]][4]), np.uint8); y0, bh = max(60, top - 60), 26
    def fr(t, dur):
        out = base.copy(); u = max(0, 1 - t / max(.1, dur - .4)); x1 = 60 + int((W - 120) * u)
        out[y0:y0 + bh, 60:W - 60] = (out[y0:y0 + bh, 60:W - 60] * .55).astype(np.uint8)
        out[y0:y0 + bh, 60:x1] = col
        return out
    return fr

def render_reel(post, out, music_offset=0):
    p = post["strand"]; slides = post["slides"]
    style = post.get("style")
    if style == "fun": FUNC["name"] = post.get("palette", "pink")
    FUN_KINDS["quiz"] = fun_quizslide; FUNC["name"] = post.get("palette", FUNC["name"])
    kinds = dict(KINDS, **FUN_KINDS) if style == "fun" else KINDS
    fns = [(kinds[s["t"]](s, p), float(s.get("dur", 3.2))) for s in slides]
    mast = mast_overlay(p); ends = [s["t"] == "end" for s in slides]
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
        if not ends[i]: fr = mast(fr)
        pr.stdin.write(np.ascontiguousarray(fr).tobytes())
    pr.stdin.close(); pr.wait()
    # poster for the kit page
    fn, dur = fns[0]; Image.fromarray(mast(fn(dur * .5, dur))).resize((360, 640), Image.LANCZOS).save(out[:-4] + "-poster.jpg", quality=80)
    print("reel", out, f"{total:.1f}s")

def render_image_doc(post, out):  # old document-style layout, kept for reference
    p = post["strand"]; s = post["layout"]; w, h = 1080, 1350
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    im = background(p, w, h); d = ImageDraw.Draw(im); y = mast_paste(im, p) + 34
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

# ---------- sleek image posts (Dec 26): photo poster, big headline, glass chips, phone mockup, CTA pill ----------
def _hl_tokens(text):
    """Words with a highlight flag. *word* is highlighted; with no asterisks, the audience opener up to the first comma is."""
    if "*" not in text:
        i = text.find(",")
        if 0 < i <= 42: text = "*" + text[:i + 1] + "*" + text[i + 1:]
    out, on = [], False
    for part in re.split(r"(\*)", text):
        if part == "*": on = not on; continue
        for w_ in part.split(" "):
            if w_: out.append((w_, on))
    return out

def _hl_lines(d, toks, f, maxw):
    lines, cur, cw = [], [], 0; sp = d.textlength(" ", font=f)
    for w_, on in toks:
        tw = d.textlength(w_, font=f)
        if cur and cw + sp + tw > maxw: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + tw; cur.append((w_, on, tw))
    if cur: lines.append(cur)
    return lines

def _glass(im, box, r=28, tint=(255, 255, 255), alpha=34):
    x0, y0, x1, y1 = [int(v) for v in box]
    reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(22))
    reg = Image.blend(reg, Image.new("RGB", reg.size, tint), alpha / 255)
    m = rounded_mask(x1 - x0, y1 - y0, r); im.paste(reg, (x0, y0), m)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), r, outline=(255, 255, 255), width=2)

def _shadowed(card, blur=26, off=(0, 22), op=150):
    a = card.split()[3]; pad = blur * 3
    sh = Image.new("RGBA", (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", card.size, (0, 0, 0, op)), (pad + off[0], pad + off[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(card, (pad, pad)); return sh, pad

def _phone(shot, sw_=372, sh_=800):
    bez = 16; W2, H2 = sw_ + bez * 2, sh_ + bez * 2
    ph = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, W2 - 1, H2 - 1), 60, fill=(16, 18, 26, 255), outline=(70, 76, 92, 255), width=3)
    w0, h0 = shot.size; sc = shot.resize((sw_, int(sw_ * h0 / w0)), Image.LANCZOS)
    scr = Image.new("RGB", (sw_, sh_), (255, 255, 255)); scr.paste(sc.crop((0, 0, sw_, min(sh_, sc.height))), (0, 0))
    ph.paste(scr, (bez, bez), rounded_mask(sw_, sh_, 46))
    d.rounded_rectangle((W2 // 2 - 52, bez + 12, W2 // 2 + 52, bez + 40), 14, fill=(16, 18, 26, 255))
    return ph

def _browser(shot, fw=900, fh=520):
    top = 54; card = Image.new("RGBA", (fw, fh + top), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, fw - 1, fh + top - 1), 30, fill=(245, 246, 250, 255))
    for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse((26 + k * 34, 18, 44 + k * 34, 36), fill=c)
    w0, h0 = shot.size; sc = shot.resize((fw, int(fw * h0 / w0)), Image.LANCZOS)
    scr = Image.new("RGB", (fw, fh), (255, 255, 255)); scr.paste(sc.crop((0, 0, fw, min(fh, sc.height))), (0, 0))
    m = Image.new("L", (fw, fh), 255); md = ImageDraw.Draw(m); md.rectangle((0, 0, fw, fh), fill=255)
    bm = rounded_mask(fw, fh + 30, 30).crop((0, 30, fw, fh + 30)); card.paste(scr, (0, top), bm); return card

def render_image(post, out, _yoff=0, _measure=False):
    """Sleek poster with room to breathe (Dec 26): wide margins, one idea per zone, max 3 points, no boxes behind text."""
    p = post["strand"]; s = post["layout"]; w, h = 1080, 1350; M = 96
    bg, ac, tx, a2 = [rgb(c) for c in PAL[p]]
    dark = bg if sum(bg) < sum(ac) else (20, 20, 28)
    base = np.asarray(background(p, w, h)).astype(np.float32)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    base = base * (0.55 + 0.15 * (1 - yy)) * (1 - 0.35 * np.clip((yy - .5) / .5, 0, 1))
    gx, gy = np.meshgrid(np.linspace(0, 1, w // 8), np.linspace(0, 1, h // 8))
    glow = np.exp(-(((gx - .95) / .5) ** 2 + ((gy - .02) / .3) ** 2))[..., None] * np.array(ac, np.float32) * .26
    glow += np.exp(-(((gx - .0) / .45) ** 2 + ((gy - 1.0) / .3) ** 2))[..., None] * np.array(a2, np.float32) * .14
    base = np.clip(base + cv2.resize(glow.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), 0, 255)
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im)
    y = mast_paste(im, p, x=M - 16, y=64, scale=0.8) + 78 + _yoff
    if s.get("pill"):
        ft = font("bold", 24); tag = s["pill"].upper()
        tw_ = sum(d.textlength(ch, font=ft) + 3 for ch in tag) + 26; x = (w - tw_) / 2
        d.ellipse((x, y + 9, x + 12, y + 21), fill=ac); x += 26
        for ch in tag: d.text((x, y), ch, font=ft, fill=ac); x += d.textlength(ch, font=ft) + 3
        y += 64
    shot = None
    if s.get("img"):
        shot = screen_img(s["img"]); sw, sh = shot.size
        if s.get("crop"): cx0, cy0, cx1, cy1 = s["crop"]; shot = shot.crop((int(cx0 * sw), int(cy0 * sh), int(cx1 * sw), int(cy1 * sh)))
    land = shot is not None and shot.size[0] > shot.size[1] * 1.15
    items = s.get("items", [])[:3]
    side = shot is not None and not land and bool(items)
    # headline
    toks = _hl_tokens(s["head"]); fs = s.get("hfs", 66)
    while True:
        f = ImageFont.truetype(os.path.join(FONTS, "plus-jakarta-sans-latin-800-normal.woff"), fs)
        lines = _hl_lines(d, toks, f, w - 2 * M - 40)
        if len(lines) <= 3 or fs <= 50: break
        fs -= 3
    spw = d.textlength(" ", font=f)
    for ln in lines:
        gap = int(fs * .22)   # extra room where a highlight starts or ends, so the shape never touches a word
        adds = [gap if (i_ > 0 and ln[i_][1] != ln[i_ - 1][1]) else 0 for i_ in range(len(ln))]
        lw = sum(t[2] for t in ln) + spw * (len(ln) - 1) + sum(adds); x = (w - lw) / 2; xs = []
        for (w_, on, tw), ad in zip(ln, adds): x += ad; xs.append(x); x += tw + spw
        k = 0
        while k < len(ln):
            if ln[k][1]:
                j = k
                while j + 1 < len(ln) and ln[j + 1][1]: j += 1
                run = " ".join(t[0] for t in ln[k:j + 1])
                bx = d.textbbox((xs[k], y), run, font=f)            # ink of the words themselves
                vy = d.textbbox((xs[k], y), "Hg", font=f)           # even height for every line: cap top to descender
                px_, py_ = int(fs * .2), int(fs * .14)
                d.rounded_rectangle((bx[0] - px_, vy[1] - py_, bx[2] + px_, vy[3] + py_), int(fs * .2), fill=ac); k = j + 1
            else: k += 1
        for (w_, on, tw), x in zip(ln, xs):
            if on: d.text((x, y), w_, font=f, fill=dark)
            else: d.text((x + 2, y + 3), w_, font=f, fill=(0, 0, 0)); d.text((x, y), w_, font=f, fill=(255, 255, 255))
        y += int(fs * 1.2)
    y += 26
    if s.get("sub") and not items:
        fsb = font("body", 30)
        for ln in wrap(d, s["sub"], fsb, 760)[:2]:
            d.text((w / 2, y), ln, font=fsb, fill=(210, 216, 228), anchor="ma"); y += 42
        y += 10
    # CTA pill
    url = s.get("url", URLS[p]); fc = font("bold", 28)
    maxw = 470 if side else w - 2 * M
    while d.textlength(url, font=fc) + 100 > maxw and fc.size > 20: fc = font("bold", fc.size - 2)
    cw, ch = int(d.textlength(url, font=fc) + 100), fc.size + 36
    def cta(x, yc):
        dd = ImageDraw.Draw(im); dd.rounded_rectangle((x, yc, x + cw, yc + ch), ch // 2, fill=ac); ay = yc + ch / 2
        dd.line((x + 28, ay, x + 50, ay), fill=dark, width=4); dd.polygon([(x + 46, ay - 9), (x + 58, ay), (x + 46, ay + 9)], fill=dark)
        dd.text((x + 72, ay), url, font=fc, fill=dark, anchor="lm")
    if side:
        # left: up to 3 points, no boxes; right: phone
        top = y + 24; colw = 470; fi = font("semi", 30); yi = top
        for i, it in enumerate(items):
            ls = wrap(d, it, fi, colw - 64)
            if yi + len(ls) * 40 > h - 220 and i >= 2: break      # no half points: drop the rest
            d.ellipse((M, yi + 4, M + 34, yi + 38), fill=ac); n = str(i + 1); fn_ = font("bold", 22)
            d.text((M + 17, yi + 21), n, font=fn_, fill=dark, anchor="mm")
            for ln in ls: d.text((M + 56, yi), ln, font=fi, fill=(240, 242, 248)); yi += 40
            yi += 30
        cta(M, max(yi + 20, h - 96 - ch) if yi + 20 + ch < h - 96 else yi + 10)
        ph = _phone(shot, 330, max(520, h - top + 40)).rotate(-4, resample=Image.BICUBIC, expand=True)
        card, pad = _shadowed(ph); im.paste(card, (w - card.width + pad - M + 20, top - pad), card)
    else:
        if items:   # points without a phone: centered list
            fi = font("semi", 32); colw = 760; x0 = (w - colw) // 2
            for i, it in enumerate(items):
                ls = wrap(d, it, fi, colw - 64)
                d.ellipse((x0, y + 4, x0 + 36, y + 40), fill=ac); d.text((x0 + 18, y + 22), str(i + 1), font=font("bold", 22), fill=dark, anchor="mm")
                for ln in ls: d.text((x0 + 58, y), ln, font=fi, fill=(240, 242, 248)); y += 42
                y += 34
            y += 6
        cta((w - cw) // 2, y); y += ch + 56
        if shot is None and not _measure and _yoff == 0:     # nothing below: center the block vertically
            off = (h - 40 - y) // 2 - 30
            if off > 40: return render_image(post, out, _yoff=off)
        if shot is not None:
            if land:
                bw = _browser(shot, 860, 500); sc_ = min(1.0, max(300, h - y + 80) / bw.height)
                cb = bw.resize((int(bw.width * sc_), int(bw.height * sc_)), Image.LANCZOS)
                card, pad = _shadowed(cb); im.paste(card, ((w - card.width) // 2, y - pad), card)
            else:
                ph = _phone(shot, 360, max(480, h - y + 40))
                card, pad = _shadowed(ph); im.paste(card, ((w - card.width) // 2, y - pad), card)
    im.save(out, quality=92)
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
        if t != "end": mast_paste(im, p)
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
                y = 190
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
                if draw_point(scratch, k) <= h - (300 if c.get("note") else 170) - (c.get("imgh", 0)): break
                k -= 0.06
            yend = draw_point(d, k)
            if c.get("img"):   # a real screenshot under the words, cropped to the space left
                shot = screen_img(c["img"]); sw, sh = shot.size
                if c.get("crop"): x0, y0, x1, y1 = c["crop"]; shot = shot.crop((int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh))); sw, sh = shot.size
                room = h - 150 - int(yend)
                fw = min(920, int(sw * room / sh)) if sh * 920 / sw > room else 920; fh = min(room, int(fw * sh / sw))
                if fh > 160:
                    shot = shot.crop((0, 0, sw, int(sw * fh / fw)))
                    im.paste(shot.resize((fw, fh), Image.LANCZOS), ((w - fw) // 2, int(yend)), rounded_mask(fw, fh, 24))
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

def platforms_for(post):
    """Where a post goes (owner's split, Dec 18): Facebook gets everything (auto-posted); TikTok and YouTube Shorts get the videos;
    Instagram gets only the AI videos ("ai": true) from Dec 28, 2026 to Jan 31, 2027 (owner, Dec 24); after that the older rule below
    returns unless the owner decides otherwise."""
    t, k = post.get("time", ""), post.get("kind")
    p = ["fb"]
    lean = "2026-12-28" <= post.get("date", "") <= "2027-01-31"
    if post.get("ai"): return ["fb", "ig", "tt", "yt"]
    if not lean and (t in ("12:00 NN", "4:00 PM", "8:00 PM") or (k == "carousel" and t in ("10:00 AM", "9:00 PM"))): p.append("ig")
    # from Dec 28, 2026 the 8:30 PM Bible Challenge reel is for Facebook only (owner, Dec 23): fewer uploads by hand
    if k == "reel" and not (t == "8:30 PM" and post.get("date", "") >= "2026-12-28"): p += ["tt", "yt"]
    return p

def brand_captions(post):
    """Owner's rule (Dec 22, 2026): every caption names Dunong, on every platform. Links don't count.
    Adds "Mula sa Dunong 🪔 dunong.org" (no link on TikTok) above the hashtags when the name is missing."""
    import re
    for k, c in (post.get("captions") or {}).items():
        if not isinstance(c, dict) or not (c.get("text") or "").strip(): continue
        seen = re.sub(r"https?://\S+|\S+\.dunong\.org\S*", " ", " ".join(str(c.get(x) or "") for x in ("title", "text")))
        if re.search(r"(?<![\w.])#?dunong(?!\.org)", seen, re.I): continue
        line = "Mula sa Dunong 🪔" + ("" if k == "tt" else " dunong.org")
        t = c["text"].rstrip(); m = re.search(r"\n+(?=#[^\n]*$)", t)
        c["text"] = t[:m.start()] + "\n" + line + "\n" + t[m.end():] if m else t + "\n" + line

def main():
    spec_path = sys.argv[1]; only = set(sys.argv[2:])
    spec = json.load(open(spec_path, encoding="utf-8"))
    outdir = os.path.join(ROOT, "kit", "media", spec["id"]); os.makedirs(outdir, exist_ok=True)
    import time
    for i, post in enumerate(spec["posts"]):
        if only and post["id"] not in only: continue
        post.setdefault("platforms", platforms_for(post))
        brand_captions(post)
        if post.get("prebuilt") or post.get("film_in"): continue   # film_in: an exported Motion film replaced the automatic reel; made elsewhere (Claude Duet films, ready images): never re-rendered
        post["v"] = int(time.time())  # cache-buster for the Kit page
        se = season_for(post["date"])
        THEME["name"] = post.get("fonts") or ("fun" if post.get("style") == "fun" else spec.get("fonts", se["fonts"]))
        CUR_BG["set"] = se["set"]; CUR_BG["season"] = se["season"]
        seasonal = post.get("seasonal") and se["season"] and any(
            os.path.exists(os.path.join(BG_DIR, f"{se['season']}-{t}.jpg")) for t in "vp")
        CUR_BG["key"] = se["season"] if seasonal else post.get("bg", post["strand"])
        if post["kind"] == "reel":
            render_reel(post, os.path.join(outdir, post["id"] + ".mp4"), music_offset=(i * 17) % 120)
        elif post["kind"] == "image":
            if post.get("layout", {}).get("type") == "quiz":
                FUNC["name"] = post.get("palette", "grape"); fun_quiz(post, os.path.join(outdir, post["id"] + ".jpg"))
            elif post.get("style") == "fun":
                FUNC["name"] = post.get("palette", "pink"); fun_image(post, os.path.join(outdir, post["id"] + ".jpg"))
            else:
                render_image(post, os.path.join(outdir, post["id"] + ".jpg"))
        elif post["kind"] == "carousel":
            render_carousel(post, outdir)
    json.dump(spec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
