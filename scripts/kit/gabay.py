"""Build kit/gabay-library.json: every Tagalog/Taglish guide page across the Dunong sites, grouped by topic,
for the Gabay pillar (guide carousels and reels). Needs local clones of the site repos side by side:
    python3 scripts/kit/gabay.py /path/to/repos      (folder holding dunong-hub, dunong-asenso, balitang-panalo, ...)
Keeps "posted" dates from the previous library so the weekly build can pick guides not posted recently.
"""
import json, os, re, sys, html

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# repo -> (strand, default topic)
SITES = {
    "dunong-lingkod": ("agapay", "Buhay-simbahan"),
    "dunong-asenso": ("asenso", "Pera, trabaho at negosyo"),
    "dunong-presyo": ("presyo", "Presyo at tipid"),
    "dunong-bantay": ("bantay", "Iwas-scam"),
    "dunong-basa": ("basa", "Pagbasa at literacy"),
    "dunong-laro": ("laro", "Laro at Biblia"),
    "damayan": ("damayan", "Burol at pakikiramay"),
    "balitang-panalo": ("balita", "Benepisyo at serbisyo ng gobyerno"),
    "dunong-hub": ("dunong", "Pamilya at tahanan"),
}
TOPIC_RULES = [  # (regex on url, topic) checked before the site default
    (r"wedding|kasal|marriage|venue", "Kasal"),
    (r"mp2|invest|ipon|savings|dividend", "Ipon at investment"),
    (r"sss|philhealth|pag-?ibig|pension|maternity|retirement|death-benefit", "Benepisyo at serbisyo ng gobyerno"),
    (r"holiday", "Holidays at long weekends"),
    (r"loan|utang|lending|interes", "Utang at pautang"),
    (r"basa|reading|pagbasa", "Pagbasa at literacy"),
]
SKIP = re.compile(r"/en/|/guides/?$|/gabay/?$|/guides/index\.html$|/gabay/index\.html$")

def title_of(path):
    try:
        s = open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return None
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    t = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else None
    return re.split(r"\s[|·–-]\s(?=[A-Z])", t)[0].strip() if t else None

def local_path(repo_dir, url):
    p = re.sub(r"^https?://[^/]+/", "", url)
    for cand in (p, p.rstrip("/") + "/index.html", p + ".html"):
        f = os.path.join(repo_dir, cand)
        if os.path.isfile(f):
            return f
    return None

def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(ROOT)
    out_path = os.path.join(ROOT, "kit", "gabay-library.json")
    old = {}
    if os.path.exists(out_path):
        for g in json.load(open(out_path, encoding="utf-8")).get("guides", []):
            old[g["url"]] = g.get("posted", [])
    guides = []
    for repo, (strand, default_topic) in SITES.items():
        d = os.path.join(base, repo); sm = os.path.join(d, "sitemap.xml")
        if os.path.exists(sm):
            urls = re.findall(r"<loc>([^<]+)</loc>", open(sm, encoding="utf-8").read())
        elif os.path.isdir(os.path.join(d, "guides")):  # no sitemap: list guides/<slug>/index.html
            host = open(os.path.join(d, "CNAME")).read().strip() if os.path.exists(os.path.join(d, "CNAME")) else repo
            urls = [f"https://{host}/guides/{x}/" for x in sorted(os.listdir(os.path.join(d, "guides")))
                    if os.path.isfile(os.path.join(d, "guides", x, "index.html"))]
        else:
            print("skip", repo, "(no clone, sitemap or guides folder)"); continue
        for u in urls:
            if not re.search(r"/(guides|gabay)/", u) or SKIP.search(u):
                continue
            if repo == "dunong-basa" and "/guides/" in u:  # English twins of the gabay pages
                continue
            topic = default_topic
            for rx, t in TOPIC_RULES:
                if re.search(rx, u, re.I) and not (repo == "dunong-lingkod" and t == "Pagbasa at literacy"):
                    topic = t; break
            f = local_path(d, u)
            guides.append({"url": u, "title": title_of(f) if f else None, "strand": strand, "topic": topic,
                           "posted": old.get(u, [])})
    topics = {}
    for g in guides:
        topics[g["topic"]] = topics.get(g["topic"], 0) + 1
    json.dump({"about": "Guide pages for the Gabay pillar. 'posted' lists dates a carousel or reel was made from the guide.",
               "topics": topics, "guides": guides},
              open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(guides), "guides;", topics)

if __name__ == "__main__":
    main()
