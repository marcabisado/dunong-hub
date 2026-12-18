"""'fun' style for playful posts (Pagbati, games, youth, kids): bright gradient, big bold type with
marker highlights (*like this*), tilted sticker labels, polaroid-style cards that pop in, sparkles.
Used when a post has "style": "fun". Imported by build.py."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

FUN = {  # gradient top-left, bottom-right, blob, ink, marker
    "pink":   ("#6A3DF0", "#FF4F9A", "#FF9F45", "#16112E", "#FFE15A"),
    "mint":   ("#0B8F86", "#1E9BFF", "#3BE0A0", "#062A2A", "#FFE15A"),
    "sunset": ("#F2412D", "#D9237A", "#FF9A3D", "#2A0F1C", "#FFE15A"),
    "grape":  ("#3B22C9", "#A43BFF", "#2FC6FF", "#120B2E", "#FFE15A"),
}

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def background(name, w, h, seed=0):
    a, b, blob, ink, mk = [np.array(rgb(c), np.float32) for c in FUN[name]]
    yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    t = np.clip((xx / (w / 4) * .45 + yy / (h / 4) * .55), 0, 1)[..., None]
    base = a * (1 - t) + b * t
    rng = np.random.default_rng(seed)
    for _ in range(3):
        cx, cy, r = rng.uniform(0, w / 4), rng.uniform(0, h / 4), rng.uniform(w / 10, w / 5)
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None]
        base = base * (1 - .38 * g) + blob * .38 * g
    img = cv2.resize(np.clip(base, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for _ in range(9):  # sparkles
        x, y, s = rng.uniform(40, w - 40), rng.uniform(40, h - 40), rng.uniform(10, 26)
        sparkle(d, x, y, s, (255, 255, 255))
    noise = (rng.normal(0, 6, (h, w, 1))).astype(np.float32)
    return Image.fromarray(np.clip(np.asarray(im).astype(np.float32) + noise, 0, 255).astype(np.uint8))

def sparkle(d, x, y, s, col):
    pts = []
    for k in range(8):
        ang = k * math.pi / 4; r = s if k % 2 == 0 else s * .28
        pts.append((x + r * math.cos(ang), y + r * math.sin(ang)))
    d.polygon(pts, fill=col)

def tokens(text):
    out, hl = [], False
    for part in text.replace("**", "*").split("*"):
        for w in part.split():
            if out and all(ch in ".,!?;:)" for ch in w):  # keep punctuation with the word before it
                out[-1] = (out[-1][0] + w, out[-1][1])
            else:
                out.append((w, hl))
        hl = not hl
    return out

def layout(d, text, fnt, maxw):
    lines, line, lw = [], [], 0
    sp = d.textlength(" ", font=fnt)
    for w, hl in tokens(text):
        ww = d.textlength(w, font=fnt)
        if line and lw + sp + ww > maxw:
            lines.append(line); line, lw = [], 0
        line.append((w, hl, ww)); lw += (sp if len(line) > 1 else 0) + ww
    if line: lines.append(line)
    return lines

def draw_head(d, xy, text, fnt, maxw, ink, mark, white=(255, 255, 255), gap=1.08, align="left"):
    """Big headline: white words with an ink drop shadow; *marked* words on a marker band."""
    x0, y = xy; sp = d.textlength(" ", font=fnt); lh = int(fnt.size * gap)
    for line in layout(d, text, fnt, maxw):
        tw = sum(ww for _, _, ww in line) + sp * (len(line) - 1)
        x = x0 if align == "left" else x0 + (maxw - tw) / 2
        for w, hl, ww in line:
            if hl:
                pad = fnt.size * .12
                d.rounded_rectangle((x - pad, y + fnt.size * .12, x + ww + pad, y + fnt.size * 1.08), int(fnt.size * .18), fill=mark)
                d.text((x, y), w, font=fnt, fill=ink)
            else:
                sh = max(4, fnt.size // 13)
                d.text((x + sh, y + sh), w, font=fnt, fill=ink)
                d.text((x, y), w, font=fnt, fill=white)
            x += ww + sp
        y += lh
    return y

def head_height(d, text, fnt, maxw, gap=1.08):
    return len(layout(d, text, fnt, maxw)) * int(fnt.size * gap)

def fit(d, text, fontf, kind, size, maxw, maxlines):
    while size > 34:
        if len(layout(d, text, fontf(kind, size), maxw)) <= maxlines: break
        size -= 4
    return fontf(kind, size)

def sticker(text, fnt, ink, fill=(255, 255, 255), angle=-5):
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw = d0.textlength(text, font=fnt); pw, ph = int(tw + fnt.size * 1.3), int(fnt.size * 1.8)
    im = Image.new("RGBA", (pw + 16, ph + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, pw + 10, ph + 10), ph // 2, fill=ink)  # hard shadow
    d.rounded_rectangle((2, 2, pw + 2, ph + 2), ph // 2, fill=fill, outline=ink, width=4)
    d.text((2 + fnt.size * .65, 2 + fnt.size * .32), text, font=fnt, fill=ink)
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def polaroid(img, width, angle, ink, border=22):
    w = width; h = int(img.height * w / img.width)
    card = Image.new("RGBA", (w + border * 2, h + border * 2 + 20), (255, 255, 255, 255))
    card.paste(img.convert("RGB").resize((w, h), Image.LANCZOS), (border, border))
    shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow); sd.rectangle((40, 40, card.width + 30, card.height + 30), fill=rgb_a(ink, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    shadow.alpha_composite(card, (20, 20))
    return shadow.rotate(angle, expand=True, resample=Image.BICUBIC)

def rgb_a(h, a): r, g, b = rgb(h); return (r, g, b, a)

def ease_back(u):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def overlay(base, layer, cx, cy, scale=1.0):
    """Alpha-composite an RGBA PIL layer centred at (cx, cy) with a scale, onto a uint8 RGB array (copy)."""
    out = base.copy()
    L = np.asarray(layer)
    if scale != 1.0:
        L = cv2.resize(L, (max(1, int(L.shape[1] * scale)), max(1, int(L.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = L.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(out.shape[1], x0 + w), min(out.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return out
    sub = L[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    a = sub[..., 3:4] / 255.0
    out[Y0:Y1, X0:X1] = (out[Y0:Y1, X0:X1].astype(np.float32) * (1 - a) + sub[..., :3] * a).astype(np.uint8)
    return out
