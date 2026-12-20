"""Builds the Dunong search index: hanap/index.json, used by dunong.org/hanap/.

It reads every Dunong site's sitemap, opens each page, and keeps what search needs:
address, title, description, main heading, which Dunong site it belongs to, what kind
of page it is (home, tool, guide, info) and its language.

Runs by itself every day on GitHub (.github/workflows/search-index.yml), so new tools
and guides appear in search without anyone doing anything. It can also run by hand:

    python3 scripts/search_index.py                 # reads the live sites
    python3 scripts/search_index.py --local ../     # reads local copies of the repos (folder holding them)

Left out: pages marked noindex, redirects, Balitang Panalo's daily news stories (they come
and go; the site has its own lists), and the private Kit.
"""
import json, os, re, sys, html as H
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "hanap", "index.json")

# Every Dunong site, in the order of the Dunong strip. Add a new strand here.
SITES = [
    ("dunong",  "Dunong",           "dunong.org",         "dunong-hub",      "#14386c", "https://dunong.org/assets/logo-96.png"),
    ("balita",  "Balitang Panalo",  "balita.dunong.org",  "balitang-panalo", "#ffb733", "https://dunong.org/assets/strands/balita-128.png"),
    ("basa",    "Dunong Basa",      "basa.dunong.org",    "dunong-basa",     "#63cccb", "https://dunong.org/assets/strands/basa-128.png"),
    ("agapay",  "Dunong Agapay",    "agapay.dunong.org",  "dunong-lingkod",  "#e3c786", "https://dunong.org/assets/strands/agapay-128.png"),
    ("damayan", "Dunong Damayan",   "damayan.dunong.org", "damayan",         "#d9842f", "https://dunong.org/assets/strands/damayan-128.png"),
    ("presyo",  "Dunong Presyo",    "presyo.dunong.org",  "dunong-presyo",   "#2f7fd0", "https://dunong.org/assets/strands/presyo-128.png"),
    ("laro",    "Dunong Laro",      "laro.dunong.org",    "dunong-laro",     "#8fcf6a", "https://dunong.org/assets/strands/laro-128.png"),
    ("bantay",  "Dunong Bantay",    "bantay.dunong.org",  "dunong-bantay",   "#d9684f", "https://dunong.org/assets/strands/bantay-128.png"),
    ("asenso",  "Dunong Asenso",    "asenso.dunong.org",  "dunong-asenso",   "#1b6b3a", "https://dunong.org/assets/strands/asenso-128.png"),
]

SKIP_PATHS = ("/kit/", "/kuwento/", "/petsa/", "/reels/", "/hanap/", "/404")
GUIDE_DIRS = {"guides", "gabay", "kategorya", "lugar", "board-exam-results", "kalendaryo", "ruta", "pamasahe"}
INFO_WORDS = {"privacy", "privacy.html", "tungkol", "tungkol.html", "about", "terms", "copyright", "feedback",
              "sundan", "pangako", "mod"}
BRAND_TAIL = re.compile(r"\s*[|·–—-]\s*(Dunong(\s+\w+)?|Balitang Panalo|Awitan|Pangaral|Tunog|Takda)\s*$", re.I)

LOCAL = None  # folder holding the repos, for --local


def fetch(url):
    if LOCAL:
        u = urlparse(url)
        repo = next((s[3] for s in SITES if s[2] == u.netloc), None)
        if not repo:
            return ""
        p = os.path.join(LOCAL, repo, u.path.lstrip("/"))
        for cand in (p, os.path.join(p, "index.html"), p + ".html"):
            if os.path.isfile(cand):
                return open(cand, encoding="utf-8", errors="ignore").read()
        return ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DunongSearchIndex/1.0 (+https://dunong.org/hanap/)"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception as e:
        print("  skip", url, e)
        return ""


def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", H.unescape(s)).strip()


def meta(html, name):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(name), html)
    return H.unescape(m.group(1)).strip() if m else ""


def kind_of(key, path):
    parts = [p for p in path.split("/") if p]
    if parts and parts[0] == "en":
        parts = parts[1:]
    if not parts:
        return "home"
    if parts[-1] in INFO_WORDS or parts[0] in INFO_WORDS:
        return "page"
    if any(p in GUIDE_DIRS for p in parts):
        return "guide"
    if key in ("bantay",) and parts[0] not in ("na-scam-ako", "saan-magreport", "report", "scammed"):
        return "guide"
    if key == "dunong":
        return "page"
    if key == "balita":
        return "guide"
    return "tool"


def page(key, url):
    s = fetch(url)
    if not s or 'http-equiv="refresh"' in s or re.search(r'<meta name="robots" content="[^"]*noindex', s):
        return None
    m = re.search(r"<title\b[^>]*>(.*?)</title>", s, re.S)
    title = BRAND_TAIL.sub("", text(m.group(1) if m else ""))
    if " | " in title and len(title.rsplit(" | ", 1)[0]) >= 15:
        title = title.rsplit(" | ", 1)[0]   # "Page | Site" -> "Page"; the result already shows the site
    te = re.search(r'<title\b[^>]*data-en="([^"]*)"', s)
    title_en = BRAND_TAIL.sub("", H.unescape(te.group(1))) if te else ""
    if not title or title.lower().startswith(("moved", "lumipat")):
        return None
    # the visible main heading (outside scripts)
    body = re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S)
    h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", body, re.S)
    h1 = text(h1.group(1)) if h1 else ""
    desc = meta(s, "description")[:170]
    lm = re.search(r'<html[^>]*\blang="([^"]+)"', s)
    lang = "en" if lm and lm.group(1).lower().startswith("en") else "tl"
    path = urlparse(url).path
    if "/en/" in path or path.startswith("/en"):
        lang = "en"
    if key == "agapay" and kind_of(key, path) != "guide":
        lang = "*"   # Agapay tools switch between Tagalog and English on the page
    if title_en and title_en != title:
        lang = "*"   # the page switches between Tagalog and English itself
        h1 = (h1 + " · " if h1 and h1.lower() != title.lower() else "") + title_en
    row = [url, title, desc, h1 if h1 and h1.lower() != title.lower() else "", key, kind_of(key, path), lang]
    return row


def sitemap(host):
    s = fetch(f"https://{host}/sitemap.xml")
    urls = [H.unescape(u).strip() for u in re.findall(r"<loc>([^<]+)</loc>", s)]
    if f"https://{host}/" not in urls:
        urls.insert(0, f"https://{host}/")
    return [u for u in urls if not any(p in urlparse(u).path for p in SKIP_PATHS)]


def main():
    global LOCAL
    if "--local" in sys.argv:
        LOCAL = os.path.abspath(sys.argv[sys.argv.index("--local") + 1])
    jobs = []
    for key, name, host, repo, color, icon in SITES:
        urls = sitemap(host)
        print(f"{host}: {len(urls)} pages")
        jobs += [(key, u) for u in urls]
    with ThreadPoolExecutor(8) as ex:
        rows = [r for r in ex.map(lambda j: page(*j), jobs) if r]
    seen, docs = set(), []
    for r in rows:
        if r[0] in seen:
            continue
        seen.add(r[0])
        docs.append(r)
    data = {
        "v": 1,
        "sites": {k: {"n": n, "u": f"https://{h}/", "c": c, "i": i} for k, n, h, _, c, i in SITES},
        # url, title, description, main heading, site, kind (home|tool|guide|page), language (tl|en|*)
        "docs": docs,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"search index: {len(docs)} pages, {os.path.getsize(OUT)//1024} KB")


if __name__ == "__main__":
    main()
