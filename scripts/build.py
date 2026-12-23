#!/usr/bin/env python3
"""Builds the dunong.org hub pages into the site folder given as argv[1]."""
import json, os, sys, html

OUT = sys.argv[1]
BASE = "https://dunong.org"
UPDATED = "2026-12-05"
UPDATED_TL = "Disyembre 5, 2026"
HOME_UPDATED = "2026-12-17"

STRANDS = [
    dict(key="balita", name="Balitang Panalo", emo='<img class="si" src="/assets/strands/balita-128.png" alt="" width="128" height="128">', c="#ffb733", url="https://balita.dunong.org/",
         host="balita.dunong.org",
         tag="Good news para sa bawat Pilipino, araw-araw.",
         desc="Mabubuting balita mula sa official pages ng gobyerno, LGUs at news sites, isinulat sa simpleng Taglish. Laging may source, walang pulitika.",
         items=[("Top 10 good news ngayong linggo", "https://balita.dunong.org/"),
                ("Gabay sa benefits, ayuda at libreng serbisyo", "https://balita.dunong.org/gabay/"),
                ("Kalendaryo ng holidays at long weekends", "https://balita.dunong.org/kalendaryo/"),
                ("Board exam results: listahan ng passers at schedule", "https://balita.dunong.org/board-exam-results/")],
         go="Basahin ang good news"),
    dict(key="basa", name="Dunong Basa", emo='<img class="si" src="/assets/strands/basa-128.png" alt="" width="128" height="128">', c="#63cccb", url="https://basa.dunong.org/",
         host="basa.dunong.org",
         tag="Bible-based reading practice para sa mga bata.",
         desc="Para bumilis at gumaling sa pagbasa ang mga bata gamit ang mga kuwento at verses mula sa Biblia, sa kontekstong Pilipino, at para matutong magbasa ng nota. Para sa tutors, teachers at magulang.",
         apps=[("Bihasa", "Bumilis at gumaling sa pagbasa gamit ang mga kuwento mula sa Biblia. 48 lessons para sa Grades 1–6, gumagana kahit walang internet.", "https://basa.dunong.org/bihasa/", "Buksan ang Bihasa"),
               ("Paano Magbasa ng Nota", "8-week course para sa first-timers: magbasa ng nota, tumugtog ng piano at umawit mula sa hymn sheet.", "https://basa.dunong.org/nota/", "Buksan ang gabay")],
         items=[],
         go="Simulan ang pagbasa"),
    dict(key="agapay", name="Dunong Agapay", emo='<img class="si" src="/assets/strands/agapay-128.png" alt="" width="128" height="128">', c="#e3c786", url="https://agapay.dunong.org/",
         host="agapay.dunong.org",
         tag="Libreng tools para sa church, school at iba pang organization.",
         desc="Mula sa songs, sermon at sound hanggang sa church TV, greeting cards, certificates, papeles ng kasal at schedule ng worship team. Walang sign-up, walang account, walang password na kailangang tandaan.",
         items=[("Awitan: lyrics at chords app ng worship team", "https://agapay.dunong.org/songs/"),
                ("Awitan Presenter: lyrics sa church TV at livestream", "https://agapay.dunong.org/presenter/"),
                ("Pangaral: Bible verse slides mula sa sermon", "https://agapay.dunong.org/sermon-slides/"),
                ("Tunog: sound coach ng worship team sa phone", "https://agapay.dunong.org/sound/"),
                ("Takda: schedule ng worship team", "https://agapay.dunong.org/scheduler/"),
                ("Pagbati: birthday at anniversary cards para sa members", "https://agapay.dunong.org/pagbati/"),
                ("Certificate Maker", "https://agapay.dunong.org/certificate/"),
                ("ID Maker", "https://agapay.dunong.org/id/"),
                ("CRASM Document Maker: papeles ng pastor para makapagkasal", "https://agapay.dunong.org/crasm/"),
                ("Affidavit of Change of Venue: kasal sa labas ng church", "https://agapay.dunong.org/change-of-venue/"),
                ("Registration Form na may QR code", "https://agapay.dunong.org/register/"),
                ("Raffle Draw para sa church TV", "https://agapay.dunong.org/raffle/"),
                ("Bible Illustrations para sa bata", "https://agapay.dunong.org/bible-illustrations/")],
         go="Buksan ang tools"),
    dict(key="damayan", name="Dunong Damayan", emo='<img class="si" src="/assets/strands/damayan-128.png" alt="" width="128" height="128">', c="#d9842f", url="https://damayan.dunong.org/",
         host="damayan.dunong.org",
         tag="Libreng tulong para sa pamilyang namatayan.",
         desc="Isang link para sa lamay: schedule ng burol, direksyon, pakikiramay at abuloy na diretso sa GCash o Maya ng pamilya. May mga gabay din sa DSWD burial assistance, death benefits at papeles. Libre, walang app, walang account.",
         items=[("Akay: libreng page ng burol at abuloy", "https://damayan.dunong.org/akay/"),
                ("Paano mag-apply ng DSWD burial assistance (AICS)", "https://damayan.dunong.org/guides/dswd-burial-assistance/"),
                ("SSS, GSIS at Pag-IBIG: funeral at death benefits", "https://damayan.dunong.org/guides/sss-gsis-pagibig-death-benefits/"),
                ("Gabay sa gastos, papeles at programa sa lamay", "https://damayan.dunong.org/guides/")],
         go="Buksan ang Damayan"),
    dict(key="presyo", name="Dunong Presyo", emo='<img class="si" src="/assets/strands/presyo-128.png" alt="" width="128" height="128">', c="#2f7fd0", fg="#ffffff", url="https://presyo.dunong.org/",
         host="presyo.dunong.org",
         tag="Libreng tools para malaman ang presyo.",
         desc="Para makita kung magkano at saan mas mura bago bumili o bumiyahe, at kung tama ang singil sa iyo. Presyo ng gas, ruta at pamasahe sa commute, ₱20 na bigas, bayad sa padala at opisyal na bayad sa papeles sa gobyerno. Walang sign-up.",
         items=[("Krudo: saan pinakamura ang gas ngayon", "https://presyo.dunong.org/krudo/"),
                ("Commute Mo: ruta at pamasahe sa jeep, bus, LRT at MRT", "https://presyo.dunong.org/commute/"),
                ("₱20 na Bigas: qualified ka ba at magkano ang matitipid?", "https://presyo.dunong.org/bigas/"),
                ("Padala Check: saan pinakamura magpadala?", "https://presyo.dunong.org/padala/"),
                ("Presyo ng Papeles: magkano dapat ang bayad sa gobyerno?", "https://presyo.dunong.org/papeles/"),
                ("Gabay sa gas, bigas, padala at papeles", "https://presyo.dunong.org/guides/")],
         go="Buksan ang Presyo"),
    dict(key="laro", name="Dunong Laro", emo='<img class="si" src="/assets/strands/laro-128.png" alt="" width="128" height="128">', c="#8fcf6a", url="https://laro.dunong.org/",
         host="laro.dunong.org",
         tag="Libreng Bible games para sa mga bata at kabataan.",
         desc="Laro na may aral mula sa Biblia, sa phone, tablet o computer, pati games para sa buong church group sa projector. Walang sign-up, at may leaderboard para sa VBS at Sunday School.",
         items=[("Shepherd Squad: Road to Zion", "https://laro.dunong.org/shepherd-squad/"),
                ("Shepherd Squad: Training Camp (crossword, word search, maze at iba pa)", "https://laro.dunong.org/training-camp/"),
                ("Shepherd Squad: Tactics (Bible strategy game)", "https://laro.dunong.org/tactics/"),
                ("Bible Bakbakan: Family Feud-style na survey game", "https://laro.dunong.org/bakbakan/"),
                ("Bible Quiz Bee sa projector", "https://laro.dunong.org/quizbee/"),
                ("Bible Climb: Millionaire-style na Bible quiz", "https://laro.dunong.org/climb/"),
                ("Bible Henyo: Pinoy Henyo-style na hulaan", "https://laro.dunong.org/henyo/"),
                ("Bible Sino Ako?: clue-by-clue na hulaan", "https://laro.dunong.org/sinoako/"),
                ("Bible Pa-Quiz: Bible quiz posts para sa FB group", "https://laro.dunong.org/pa-quiz/"),
                ("Guides para sa magulang at teacher", "https://laro.dunong.org/guides/")],
         go="Maglaro na"),
    dict(key="bantay", name="Dunong Bantay", emo='<img class="si" src="/assets/strands/bantay-128.png" alt="" width="128" height="128">', c="#d9684f", url="https://bantay.dunong.org/",
         host="bantay.dunong.org",
         tag="Libreng gabay laban sa scam.",
         desc="Simpleng paliwanag ng mga karaniwang scam sa Pilipinas: paano ito gumagana, paano makikilala, at ano ang gagawin. Sa Taglish at English.",
         items=[("Na-scam ka? Step-by-step na gagawin ngayon", "https://bantay.dunong.org/na-scam-ako"),
                ("OTP at MPIN scam", "https://bantay.dunong.org/gabay/otp-mpin-scam"),
                ("Task scam at pekeng online job", "https://bantay.dunong.org/gabay/task-job-scam"),
                ("Parcel, loan app, love scam, pekeng ayuda at iba pa", "https://bantay.dunong.org/gabay/"),
                ("Saan magre-report ng scam (1326)", "https://bantay.dunong.org/saan-magreport")],
         go="Basahin ang mga gabay"),
    dict(key="asenso", name="Dunong Asenso", emo='<img class="si" src="/assets/strands/asenso-128.png" alt="" width="128" height="128">', c="#1b6b3a", fg="#ffffff", url="https://asenso.dunong.org/",
         host="asenso.dunong.org",
         tag="Libreng tools para sa negosyo, sahod at pera.",
         desc="Para sa sari-sari store, carinderia, home baker at bawat manggagawang Pilipino: POS, costing ng produkto, take-home pay at tunay na gastos ng utang. Libre at walang sign-up.",
         items=[("Sahod: take-home pay at 13th month pay calculator", "https://asenso.dunong.org/sahod/"),
                ("Hiram: tunay na gastos ng online loan, SSS at Pag-IBIG loan", "https://asenso.dunong.org/hiram/"),
                ("Tinda: libreng POS para sa sari-sari store at carinderia (Beta)", "https://asenso.dunong.org/tinda/"),
                ("Puhunan: costing at presyo ng produktong pagkain (Beta)", "https://asenso.dunong.org/puhunan/"),
                ("Gabay sa negosyo, sahod, SSS, Pag-IBIG at pautang", "https://asenso.dunong.org/guides/")],
         go="Buksan ang Asenso"),
]

GUIDES = [
    dict(slug="libreng-tools-para-sa-maliit-na-church", en_slug="free-digital-tools-for-small-churches",
         title="Libreng Digital Tools para sa Maliit na Church: Gabay sa Pastor",
         short="Libreng digital tools para sa maliit na church",
         desc="Libreng tools para sa certificates, IDs, registration, raffle at sermon slides, kahit ikaw lang ang gumagawa ng lahat sa church. May kalendaryo para sa buong taon.",
         blurb="Certificates, IDs, registration, raffle at sermon slides, kahit ikaw lang ang gumagawa. May kalendaryo para sa buong taon.",
         strand="agapay"),
    dict(slug="paano-turuan-magbasa-ang-bata-sa-bahay", en_slug="teach-your-child-to-read-at-home",
         title="Paano Turuan Magbasa ang Bata sa Bahay: 15 Minuto Araw-araw",
         short="Paano turuan magbasa ang bata sa bahay",
         desc="Simpleng 15-minute routine para bumilis at gumaling sa pagbasa ang batang Grade 1 hanggang 6 sa bahay, gamit ang repeated reading at kuwento mula sa Biblia.",
         blurb="Isang simpleng routine para sa Grades 1 hanggang 6: warm-up, read-aloud, sabayang pagbasa at repeated reading.",
         strand="basa"),
    dict(slug="paano-malaman-kung-totoo-ang-balita", en_slug="how-to-tell-if-news-is-true",
         title="Paano Malaman Kung Totoo ang Balita: 7 Tanong Bago Mag-share",
         short="Paano malaman kung totoo ang balita",
         desc="Pitong simpleng tanong para malaman kung totoo ang balita o post bago mo i-share, at paano iwasan ang ayuda scams at pekeng announcements.",
         blurb="Pitong tanong bago mag-share, at paano iwasan ang pekeng ayuda announcements at scams.",
         strand="balita"),
    dict(slug="paano-turuan-ang-bata-ng-biblia-sa-bahay", en_slug="teach-your-child-the-bible-at-home",
         title="Paano Turuan ang Bata ng Biblia sa Bahay: Family Bible Time",
         short="Paano turuan ang bata ng Biblia sa bahay",
         desc="Isang 15-minute family Bible time na kaya ng kahit sinong magulang: kanta, kuwento, tanong, memory verse, dasal at laro. May gabay ayon sa edad at lingguhang plano.",
         blurb="Kanta, kuwento, tanong, memory verse, dasal at laro sa loob ng 15 minuto, may gabay ayon sa edad.",
         strand="laro"),
]
S = {s["key"]: s for s in STRANDS}
FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">')


def esc(t):
    return html.escape(t, quote=True)


def lang_switch(lang, path, alt):
    tl, en = (path, alt) if lang == "fil" else (alt, path)
    def a(href, code, label):
        cur = ' aria-current="page"' if code == lang else ""
        return f'<a href="{href}" lang="{code}" hreflang="{code}" data-lang="{code}"{cur}>{label}</a>'
    return f'<div class="lang" role="group" aria-label="Wika / Language">{a(tl, "fil", "Tagalog")}{a(en, "en", "English")}</div>'


def head(title, desc, path, ld=None, og_type="website", lang="fil", alt=None):
    url = BASE + path
    en = lang == "en"
    if alt:
        tl_p, en_p = (alt, path) if en else (path, alt)
        alts = (f'<link rel="alternate" hreflang="fil" href="{BASE}{tl_p}"><link rel="alternate" hreflang="en" href="{BASE}{en_p}">'
                f'<link rel="alternate" hreflang="x-default" href="{BASE}{tl_p}">')
        # Remembers the visitor's language choice and opens the matching page next time.
        remember = ("<script>(function(){var k='dunong-lang';try{var p=localStorage.getItem(k);"
                    f"if(p&&p!=='{lang}')location.replace('{alt}'+location.hash)}}catch(e){{}}"
                    "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-lang]');"
                    "if(a)try{localStorage.setItem(k,a.getAttribute('data-lang'))}catch(e){}})})()</script>")
        switch = lang_switch(lang, path, alt)
    else:
        alts = remember = switch = ""
    home_p = "/en/" if en else "/"
    nav = (f'<a href="/hanap/?l=en"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" style="vertical-align:-3px;margin-right:4px"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.6"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>Search</a><a href="/en/#sites">Sites</a><a href="/en/guides/">Guides</a><a href="/en/about/">About</a>' if en else
           '<a href="/hanap/"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" style="vertical-align:-3px;margin-right:4px"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.6"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>Hanap</a><a href="/#sites">Sites</a><a href="/gabay/">Guides</a><a href="/tungkol/">Tungkol</a>')
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#14386c">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Dunong">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/og.png"><meta property="og:locale" content="{"en_US" if en else "fil_PH"}">
<meta name="twitter:card" content="summary_large_image">
{lds}
{FONT}
<link rel="stylesheet" href="/assets/site.css?v=wm">
{remember}
</head>
<body>
<header class="top"><a href="{home_p}"><img src="/assets/logo-96.png" alt="" width="40" height="40"><span class="wm" role="img" aria-label="Dunong"></span></a><nav aria-label="{"Main menu" if en else "Pangunahing menu"}">{nav}</nav>{switch}</header>
'''


def fam_list():
    return "".join(f'<li><a href="{s["url"]}" style="--c:{s["c"]}"><b>{s["emo"]} {s["name"]}</b><span>{s["tag"]}</span></a></li>' for s in STRANDS)


def foot(lang="fil"):
    links = " · ".join(f'<a href="{s["url"]}">{s["name"]}</a>' for s in STRANDS)
    pages = ('<a href="/en/guides/">Guides</a> · <a href="/en/about/">About</a> · <a href="/en/feedback/">Feedback</a> · <a href="/en/privacy/">Privacy</a>' if lang == "en" else
             '<a href="/gabay/">Guides</a> · <a href="/tungkol/">Tungkol</a> · <a href="/feedback/">May mali o suggestion?</a> · <a href="/privacy/">Privacy</a>')
    return f'''<footer><div class="in"><span class="brand"><img src="/assets/logo-96.png" alt="" width="30" height="30"><span class="wm" role="img" aria-label="Dunong"></span></span><span>{links}</span><span>{pages} · <a href="https://www.facebook.com/profile.php?id=61597358663423" rel="noopener">Facebook</a></span></div></footer>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "1165dacf41e048e7ae121510588b7a25"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
'''


def write(path, content):
    full = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Dunong", "url": BASE + "/",
       "logo": BASE + "/icon-512.png",
       "sameAs": ["https://www.facebook.com/profile.php?id=61597358663423"],
       "description": "Libreng Bible-inspired na tools, games, reading practice at good news para sa mga Pilipino.",
       "subOrganization": [{"@type": "WebSite", "name": s["name"], "url": s["url"]} for s in STRANDS]}
SITE = {"@context": "https://schema.org", "@type": "WebSite", "name": "Dunong", "url": BASE + "/", "inLanguage": "fil",
        "publisher": {"@type": "Organization", "name": "Dunong", "url": BASE + "/"}}

# ---------------- Home ----------------
def strand_card(s):
    lis = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' if u else f'<li>{esc(t)}</li>' for t, u in s["items"])
    apps = "".join((f'<a class="app" href="{u}"><b>{esc(n)}</b><span>{esc(d)}</span><em>{esc(g)} ›</em></a>' if u
                    else f'<div class="app"><b>{esc(n)}</b><span>{esc(d)}</span><em class="soon">{esc(g)}</em></div>')
                   for n, d, u, g in s.get("apps", []))
    return f'''<section class="strand" style="--c:{s["c"]}{(";--fg:"+s["fg"]) if s.get("fg") else ""}" aria-labelledby="h-{s["key"]}">
<div class="emo" aria-hidden="true">{s["emo"]}</div>
<h2 id="h-{s["key"]}">{s["name"]}</h2><p class="url">{s["host"]}</p>
<p>{esc(s["tag"])} {esc(s["desc"])}</p>
{f'<div class="apps">{apps}</div>' if apps else ''}{f'<ul>{lis}</ul>' if lis else ''}
<a class="go" href="{s["url"]}">{esc(s["go"])} ›</a>
</section>'''


def guide_cards():
    return "".join(f'<a class="card" href="/gabay/{g["slug"]}/"><h3>{esc(g["short"])}</h3><p>{esc(g["blurb"])}</p><span class="go">Basahin ›</span></a>' for g in GUIDES)


home = head("Dunong: Libreng Tools, Bible Games at Good News para sa Pilipino",
            "Dunong ang tahanan ng Balitang Panalo, Dunong Basa, Dunong Agapay, Dunong Damayan, Dunong Presyo, Dunong Laro, Dunong Bantay at Dunong Asenso: libreng good news, Bible-based reading practice, church tools, tulong sa pamilyang namatayan, presyo at pamasahe, Bible games, gabay laban sa scam at tools para sa negosyo at pera. Walang sign-up.",
            "/", [ORG, SITE], alt="/en/") + f'''<section class="hero"><div class="hero-in">
<img class="hero-logo" src="/assets/logo-480.jpg" alt="Dunong logo: isang turquoise na sinaunang ilawang langis na may apoy" width="240" height="240">
<div class="hero-txt"><small>DUNONG</small>
<h1>Karunungan at liwanag para sa bawat Pilipino</h1>
<p>Libreng good news, reading practice, church tools, tulong sa pamilyang namatayan, presyo at pamasahe, Bible games, gabay laban sa scam at tools para sa negosyo at pera, iisang pamilya. Lahat ay gumagana sa phone, tablet at computer, at walang kailangang sign-up.</p>
<p class="verse">“Ang marunong ay magliliwanag.”<cite>Hango sa Daniel 12:3</cite></p>
<form class="hero-q" action="/hanap/" method="get" role="search"><input name="q" type="search" placeholder="Hanapin ang tool o gabay: certificate, raffle, scam…" aria-label="Hanapin sa Dunong" enterkeyhint="search"><button type="submit">Hanapin</button></form>
</div></div></section>
<main class="lift"><div class="wrap">
<div class="grid two" id="sites">
{"".join(strand_card(s) for s in STRANDS)}
</div>

<section class="sec" aria-labelledby="h-ano">
<h2 id="h-ano">Ano ang Dunong?</h2>
<p class="lead">Ang “dunong” ay karunungan. Ginawa namin ito para magamit ng pamilya, teachers, tutors at churches ang tools at materials na kadalasang may bayad o mahirap gamitin. Sa bawat site, pareho ang pangako:</p>
<div class="values">
<div><b>Libre</b><span>Walang bayad ang lahat ng tools, games at lessons.</span></div>
<div><b>Walang sign-up</b><span>Buksan lang at gamitin. Walang account o password na kailangang tandaan.</span></div>
<div><b>Para sa phone</b><span>Ginawa para sa phone, tablet at computer, pati sa mabagal na internet.</span></div>
<div><b>Biblia ang pundasyon</b><span>Ang mga aral at kuwento ay nakaugat sa Salita ng Diyos.</span></div>
<div><b>Para sa Pilipino</b><span>Taglish at kontekstong Pilipino, para madaling maintindihan.</span></div>
</div>
<p style="margin-top:16px"><a href="/tungkol/">Basahin ang tungkol sa Dunong ›</a></p>
</section>

<section class="sec" aria-labelledby="h-gabay">
<h2 id="h-gabay">Guides</h2>
<p class="lead">Praktikal na gabay para sa magulang, teacher, tutor at pastor.</p>
<div class="grid two">{guide_cards()}</div>
<p style="margin-top:16px"><a href="/gabay/">Tingnan ang lahat ng guides ›</a></p>
</section>
</div></main>
''' + foot()
write("/", home)

# ---------------- Guides index ----------------
others = "".join(
    f'<a class="card" href="{u}" style="border-left:5px solid {S[k]["c"]}"><h3>{S[k]["emo"]} {t}</h3><p>{d}</p><span class="go">Tingnan ›</span></a>'
    for k, t, u, d in [
        ("balita", "Gabay ng Balitang Panalo", "https://balita.dunong.org/gabay/", "Paano i-claim ang benefits, ayuda at libreng serbisyo ng gobyerno."),
        ("agapay", "Guides ng Dunong Agapay", "https://agapay.dunong.org/guides/", "Awitan, Awitan Presenter at Pangaral, lyrics sa livestream, sermon slides, online registration, Christmas raffle at certificate wording."),
        ("laro", "Guides ng Dunong Laro", "https://laro.dunong.org/guides/", "Paano laruin ang Shepherd Squad, gumawa ng Bible quiz bee at Bible Family Feud, at gamitin ang games sa VBS at Sunday School."),
        ("bantay", "Gabay ng Dunong Bantay", "https://bantay.dunong.org/gabay/", "OTP scam, task scam, parcel scam, loan app, pekeng ayuda at iba pa, at saan magre-report."),
        ("asenso", "Gabay ng Dunong Asenso", "https://asenso.dunong.org/guides/", "13th month pay, kaltas sa sahod, SSS at Pag-IBIG loan, online lending app, costing ng pagkain at pagpapatakbo ng sari-sari store."),
    ])
idx_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guides ng Dunong", "url": BASE + "/gabay/",
          "hasPart": [{"@type": "Article", "headline": g["title"], "url": f"{BASE}/gabay/{g['slug']}/"} for g in GUIDES]}
gidx = head("Guides ng Dunong: Gabay para sa Magulang, Teacher at Pastor",
            "Praktikal na guides sa Taglish: pagtuturo ng pagbasa sa bahay, family Bible time, pag-check kung totoo ang balita, at libreng tools para sa maliit na church.",
            "/gabay/", [idx_ld], alt="/en/guides/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/">Dunong</a> › Guides</p>
<h1>Guides</h1><p>Praktikal na gabay sa Taglish para sa magulang, teacher, tutor at pastor.</p></div></section>
<main><div class="wrap">
<section class="sec" style="margin-top:36px"><div class="grid two">{guide_cards()}</div></section>
<section class="sec"><h2>Iba pang guides sa bawat site</h2><p class="lead">May sariling guides din ang bawat Dunong site para sa tools at content nila.</p><div class="grid">{others}</div></section>
</div></main>
''' + foot()
write("/gabay/", gidx)


# ---------------- Guide pages ----------------
def guide_page(g, body, toc=None):
    s = S[g["strand"]]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"],
          "inLanguage": "fil", "datePublished": UPDATED, "dateModified": UPDATED,
          "author": {"@type": "Organization", "name": "Dunong", "url": BASE + "/"},
          "publisher": {"@type": "Organization", "name": "Dunong", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}},
          "mainEntityOfPage": f"{BASE}/gabay/{g['slug']}/"}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Dunong", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": BASE + "/gabay/"},
        {"@type": "ListItem", "position": 3, "name": g["short"], "item": f"{BASE}/gabay/{g['slug']}/"}]}
    more = "".join(f'<a class="card" href="/gabay/{o["slug"]}/"><h3>{esc(o["short"])}</h3><p>{esc(o["blurb"])}</p></a>' for o in GUIDES if o is not g)
    return head(g["title"], g["desc"], f"/gabay/{g['slug']}/", [ld, bc], "article", alt=f"/en/guides/{g['en_slug']}/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/">Dunong</a> › <a href="/gabay/">Guides</a></p>
<h1>{esc(g["title"])}</h1><p>{esc(g["desc"])}</p><p class="meta">Huling update: {UPDATED_TL}</p></div></section>
<main><div class="wrap"><article>
{body}
<div class="box" style="border-left:5px solid {s["c"]}"><p><b>{s["emo"]} Kaugnay na site: {s["name"]}</b><br>{esc(s["tag"])} <a href="{s["url"]}">Pumunta sa {s["host"]} ›</a></p></div>
</article>
<section class="more"><h2 style="font-size:22px;margin:0 0 12px">Iba pang guides</h2><div class="grid">{more}</div></section>
</div></main>
''' + foot()


BODIES = {}
BODIES["libreng-tools-para-sa-maliit-na-church"] = '''
<p>Sa maraming maliit na church sa Pilipinas, iisa lang ang pastor na gumagawa ng halos lahat: siya ang nagpe-preach, nagtuturo sa Bible class, nag-aayos ng VBS, gumagawa ng certificates, at minsan siya pa ang nag-o-operate ng TV tuwing Sunday service. Ang gabay na ito ay para sa iyo kung ganyan ang sitwasyon mo. Ipapakita namin kung paano makakatipid ng oras gamit ang libreng digital tools, kahit phone lang ang hawak mo.</p>

<h2>Ano ang dapat hanapin sa isang tool para sa church?</h2>
<p>Hindi lahat ng “libreng” app ay talagang bagay sa maliit na church. Bago gumamit ng kahit anong tool, tingnan ang limang ito:</p>
<ol>
<li><b>Talagang libre.</b> Walang “free trial” na biglang maniningil, at walang watermark na hindi matanggal.</li>
<li><b>Walang account o password.</b> Madalas makalimutan ang password, lalo na kung minsan lang gamitin ang tool sa isang taon (gaya ng certificate maker tuwing VBS). Mas mabuti kung buksan mo lang at gamitin.</li>
<li><b>Gumagana sa phone.</b> Hindi lahat ng pastor ay may laptop. Dapat komportableng gamitin sa maliit na screen.</li>
<li><b>Hindi kumukuha ng data na hindi kailangan.</b> Lalo na kung may pangalan at impormasyon ng mga bata, piliin ang tool na nagtatabi ng data sa device mo o sa sarili mong Google account.</li>
<li><b>Madaling i-print.</b> Karamihan ng output ng church ay ipi-print pa rin: certificates, IDs, attendance. Tingnan kung kaya nito ang short bond, long bond (8.5 × 13) o A4.</li>
</ol>

<h2>Mga karaniwang gawain sa church at ang tool para dito</h2>
<table>
<thead><tr><th>Gawain</th><th>Libreng tool</th><th>Bakit nakakatipid ng oras</th></tr></thead>
<tbody>
<tr><td>Certificates (baptism, VBS, graduation, appreciation)</td><td><a href="https://agapay.dunong.org/certificate/">Certificate Maker</a></td><td>Isang beses mo lang ita-type ang listahan ng pangalan, at may isang certificate na para sa bawat tao.</td></tr>
<tr><td>Name IDs para sa VBS, camp at Sunday School</td><td><a href="https://agapay.dunong.org/id/">ID Maker</a></td><td>Maraming ID sa isang page, may cut lines, at may logo ng church.</td></tr>
<tr><td>Registration para sa events</td><td><a href="https://agapay.dunong.org/register/">Registration Form na may QR code</a></td><td>Ipo-post mo lang ang link o QR code; diretso sa sarili mong Google Sheet ang sign-ups.</td></tr>
<tr><td>Raffle sa Christmas party</td><td><a href="https://agapay.dunong.org/raffle/">Raffle Draw</a></td><td>Patas at random, full screen sa TV, at kayang sabay ang adults, youth at children.</td></tr>
<tr><td>Bible verses sa TV tuwing preaching</td><td><a href="https://agapay.dunong.org/sermon-slides/">Sermon Verse Slides</a></td><td>I-upload ang sermon at awtomatikong may slide ang bawat verse.</td></tr>
<tr><td>Larawan para sa Sunday School</td><td><a href="https://agapay.dunong.org/bible-illustrations/">Bible Illustrations</a></td><td>Handa nang i-print o ipakita sa TV, may verse at maikling kuwento.</td></tr>
<tr><td>Attendance at listahan</td><td><a href="https://agapay.dunong.org/templates/">Google Sheets Templates</a></td><td>Gumawa ng sariling kopya sa isang click; tugma ang columns sa ibang tools.</td></tr>
</tbody>
</table>

<h2>Kalendaryo: kailan mo kakailanganin ang bawat tool</h2>
<p>Mas magaan kung alam mo nang maaga kung kailan mo gagamitin ang bawat tool. Narito ang karaniwang takbo ng taon sa maraming church:</p>
<ul>
<li><b>Linggo-linggo:</b> Sermon Verse Slides para sa Sunday service; Bible Illustrations para sa Sunday School.</li>
<li><b>Marso hanggang Abril:</b> Simulan ang VBS registration gamit ang QR code. Mas maagang malaman ang bilang ng bata, mas madaling maghanda ng materials at pagkain.</li>
<li><b>Abril hanggang Mayo (VBS):</b> IDs sa unang araw, attendance araw-araw, at certificates sa closing program.</li>
<li><b>Kapag may baptism o child dedication:</b> Certificate Maker na may handang template.</li>
<li><b>Graduation ng Bible class:</b> Certificates at, kung gusto, appreciation certificates para sa teachers.</li>
<li><b>Disyembre:</b> Registration para sa Christmas party, at Raffle Draw sa TV.</li>
</ul>

<h2>Tatlong tip para hindi ka mag-isa</h2>
<h3>1. Turuan ang isang volunteer</h3>
<p>Dahil walang account na kailangan, madaling ipasa ang trabaho. Ipakita lang sa isang youth o member kung paano gamitin ang tool nang isang beses. Puwede na siyang gumawa ng certificates o mag-operate ng raffle sa susunod.</p>
<h3>2. Iisang listahan, maraming gamit</h3>
<p>Ang listahan ng pangalan mula sa registration ay puwedeng gamitin ulit sa IDs, attendance, certificates at raffle. I-type nang tama ang spelling ng pangalan sa simula pa lang para hindi na paulit-ulit ang pagtatama.</p>
<h3>3. Ingatan ang impormasyon ng mga bata</h3>
<p>Kunin lang ang impormasyong talagang kailangan: pangalan, edad, magulang at contact number, at allergies kung may pagkain. Huwag i-post sa public ang buong listahan, at humingi ng pahintulot sa magulang bago mag-post ng litrato ng bata.</p>

<div class="box"><p><b>Tandaan:</b> Ang tool ay katulong lang. Ang pinakamahalagang bahagi ng ministry ay ang oras na naibibigay mo sa mga tao. Kaya mas maraming oras na natitipid sa paperwork, mas maraming oras para sa pagdalaw, pagtuturo at pananalangin.</p></div>
'''

BODIES["paano-turuan-magbasa-ang-bata-sa-bahay"] = '''
<p>Maraming bata sa elementary ang marunong nang bumasa ng salita pero mabagal pa, putol-putol, o hindi naiintindihan ang binabasa. Hindi kailangan ng mahal na tutor para matulungan sila. Sa loob ng 15 minuto araw-araw, kaya ng magulang, kuya o ate, o volunteer tutor na makagawa ng malaking pagbabago. Ito ang simpleng routine na puwede mong sundan.</p>

<h2>Bakit mahalaga ang bilis at galing sa pagbasa?</h2>
<p>Kapag mabagal ang bata sa pagbasa, napupunta ang lahat ng lakas niya sa pag-decode ng bawat salita, kaya wala nang natitira para intindihin ang kuwento. Kapag naging mas magaan at tuloy-tuloy ang pagbasa (tinatawag itong <i>reading fluency</i>), mas naiintindihan na niya ang binabasa. Kaya ang layunin ay hindi lang bilis, kundi pagbasang tama, tuloy-tuloy at may tamang damdamin.</p>

<h2>Mga palatandaan na kailangan ng tulong ng bata</h2>
<ul>
<li>Binabaybay pa niya ang karamihan ng salita, kahit madalas na itong lumalabas.</li>
<li>Walang tigil o hinto sa tuldok at kuwit, o sobrang dalas ng hinto.</li>
<li>Hindi niya maikuwento ulit ang binasa niya.</li>
<li>Umiiwas siya sa pagbasa o madaling mainis.</li>
</ul>

<h2>Ang 15-minute routine</h2>
<table>
<thead><tr><th>Oras</th><th>Gawain</th><th>Paano</th></tr></thead>
<tbody>
<tr><td>3 minuto</td><td>Warm-up</td><td>Basahin ang 8 hanggang 10 salitang madalas lumabas sa kuwento ngayong araw. Ulitin hanggang mabasa niya nang mabilis.</td></tr>
<tr><td>3 minuto</td><td>Ikaw muna ang babasa</td><td>Basahin mo nang malakas ang maikling talata habang sinusundan niya ng daliri. Ipakita kung paano huminto sa tuldok at paano magtanong sa tandang pananong.</td></tr>
<tr><td>3 minuto</td><td>Sabayang pagbasa</td><td>Basahin ninyo nang sabay. Pagkatapos, gawin ang “echo reading”: babasa ka ng isang pangungusap, uulitin niya.</td></tr>
<tr><td>4 minuto</td><td>Repeated reading</td><td>Siya na ang babasa ng parehong talata nang dalawa o tatlong beses. Mapapansin ninyong bumibilis at gumaganda ito bawat ulit.</td></tr>
<tr><td>2 minuto</td><td>Pag-usapan</td><td>Magtanong: Sino ang nasa kuwento? Ano ang nangyari? Ano ang aral? Ano ang gagawin mo kung ikaw siya?</td></tr>
</tbody>
</table>

<h2>Paano sukatin ang progress</h2>
<p>Isang beses kada linggo, gumawa ng “one-minute reading.” Gumamit ng talatang hindi pa niya nababasa na angkop sa grade level niya. Hayaan siyang bumasa nang isang minuto, at bilangin ang salitang nabasa niya nang tama. Isulat ito sa notebook kasama ang petsa.</p>
<p>Ang mahalaga ay ihambing ang bata sa sarili niya, hindi sa ibang bata. Kung tumataas ang bilang linggo-linggo, gumagana ang routine. Kung matagal nang hindi gumagalaw, subukan ang mas madaling talata muna, at kausapin ang teacher niya.</p>

<h2>Mga tip para sa pamilyang Pilipino</h2>
<ul>
<li><b>Simulan sa wikang alam niya.</b> Kung Tagalog o ibang wika ang gamit sa bahay, mas madaling matuto muna doon. Mas madaling ilipat sa English ang kasanayan kapag malakas na siya sa unang wika.</li>
<li><b>Gumamit ng kuwentong pamilyar.</b> Mas gusto ng bata ang kuwento na may jeep, palengke, bagyo o fiesta kaysa sa mga lugar na hindi niya kilala.</li>
<li><b>Gamitin ang mga kuwento ng Biblia.</b> Maikli, may aral, at puwedeng pag-usapan ng buong pamilya. Dalawang layunin sa isang upuan: pagbasa at paglago sa pananampalataya.</li>
<li><b>Huwag ipahiya.</b> Kapag nagkamali siya, hintayin muna siyang itama ang sarili. Kung hindi niya makuha, sabihin nang mahinahon ang tamang salita at magpatuloy.</li>
<li><b>Purihin ang pagsisikap.</b> “Ang galing, mas tuloy-tuloy ka na ngayon!” ay mas nakakatulong kaysa “Ang bagal mo pa rin.”</li>
<li><b>Pare-parehong oras araw-araw.</b> Halimbawa, pagkatapos ng hapunan. Mas mabisa ang 15 minuto araw-araw kaysa isang oras minsan sa isang linggo.</li>
</ul>

<div class="vq">“Turuan mo ang bata sa daan na dapat niyang lakaran, at pagka tumanda man siya ay hindi niya hihiwalayan.”<cite>Kawikaan 22:6, Ang Biblia (1905)</cite></div>

<h2>Para sa tutors at church volunteers</h2>
<p>Kung tumutulong ka sa ilang bata nang sabay, gamitin ang parehong routine pero hatiin sila ayon sa level, hindi ayon sa edad. Ang batang Grade 4 na mabagal pa ay maaaring mas bagay sa materials ng Grade 2. Itala ang one-minute reading ng bawat bata para makita kung sino ang nangangailangan ng dagdag na oras.</p>
<p>Ginawa ang <a href="https://basa.dunong.org/">Dunong Basa</a> para sa ganitong gamit: may lessons para sa Grades 1–2, 3–4 at 5–6, may bagong lesson bawat linggo, at nakabatay ang mga kuwento sa Biblia at sa kontekstong Pilipino.</p>
'''

BODIES["paano-malaman-kung-totoo-ang-balita"] = '''
<p>Mabilis kumalat ang balita sa Facebook, TikTok at group chats, pati ang hindi totoo. May mga pekeng announcement ng ayuda, lumang balita na pinapakalat ulit, at edited screenshots. Bago ka mag-share, itanong muna ang pitong ito. Isang minuto lang, pero makakaiwas ka at ang pamilya mo sa panloloko at kalituhan.</p>

<h2>1. Sino ang source?</h2>
<p>Hanapin kung saan talaga galing ang balita. Ang official na announcement ng gobyerno ay kadalasang nasa official website (karaniwang nagtatapos sa <b>.gov.ph</b>) o sa official at verified na Facebook page ng ahensya o LGU. Kung galing lang sa page na hindi mo kilala, o sa “nag-share lang,” maghinala muna.</p>

<h2>2. Kailan ito na-post?</h2>
<p>Maraming “bagong” balita ay luma na pala. Tingnan ang petsa ng post o article. Ang ayuda o enrollment schedule noong isang taon ay hindi na totoo ngayon.</p>

<h2>3. Tugma ba ang headline sa laman?</h2>
<p>Minsan, nakakagulat ang headline pero iba ang sinasabi ng mismong article. Basahin ang buong post bago mag-react o mag-share.</p>

<h2>4. Screenshot lang ba?</h2>
<p>Madaling i-edit ang screenshot. Kung screenshot lang ng announcement ang nakita mo, hanapin ang orihinal na post sa official page. Kung hindi mo ito makita doon, malaki ang posibilidad na peke ito.</p>

<h2>5. Masyado bang maganda para maging totoo?</h2>
<p>“Libreng ₱10,000 para sa lahat, i-click lang ang link!” Ganito madalas ang scam. Tandaan ang mga ito:</p>
<ul>
<li>Hindi hinihingi ng gobyerno ang <b>OTP</b>, PIN o password mo.</li>
<li>Walang “processing fee” na kailangang bayaran para makatanggap ng ayuda.</li>
<li>Mag-ingat sa link na hindi official na website ang pinupuntahan.</li>
<li>Kung may duda, tumawag o pumunta mismo sa barangay, munisipyo o opisina ng ahensya.</li>
</ul>

<h2>6. May iba pa bang source na nagsasabi nito?</h2>
<p>Kung totoo at mahalaga ang balita, karaniwang lalabas ito sa higit sa isang mapagkakatiwalaang source: official page, at mga kilalang news organization. Kung isang page lang ang nagsasabi, maghintay muna.</p>

<h2>7. Ano ang nararamdaman ko?</h2>
<p>Ang maraming pekeng balita ay ginawa para magalit, matakot o ma-excite ka nang sobra, para agad mong i-share. Kapag malakas ang damdamin mo sa isang post, huminto muna at mag-check.</p>

<div class="box"><p><b>Checklist bago mag-share:</b></p><ol>
<li>Alam ko kung saan galing.</li><li>Bago ang petsa.</li><li>Nabasa ko ang buong post.</li><li>Nakita ko ang orihinal, hindi lang screenshot.</li><li>Walang hinihinging OTP, password o bayad.</li><li>May ibang mapagkakatiwalaang source.</li><li>Hindi lang damdamin ang nagtutulak sa akin.</li></ol></div>

<h2>Kung nakapag-share ka na ng mali</h2>
<p>Normal ito, at nangyayari sa lahat. I-delete ang post, o mag-comment na hindi pala totoo at ilagay ang tamang impormasyon. Kung nasa group chat, sabihan ang grupo. Mas mabuti ang itama kaysa hayaang kumalat pa.</p>

<div class="vq">“Pinaniniwalaan ng musmos ang bawa't salita: nguni't ang mabait ay tumitinging mabuti sa kaniyang paglakad.”<cite>Kawikaan 14:15, Ang Biblia (1905)</cite></div>

<h2>Saan makakabasa ng balitang may source?</h2>
<p>Sa <a href="https://balita.dunong.org/">Balitang Panalo</a>, bawat good news ay may link sa pinanggalingan, mula sa official pages ng gobyerno, LGUs at news sites, para ikaw mismo ang makapag-check.</p>
'''

BODIES["paano-turuan-ang-bata-ng-biblia-sa-bahay"] = '''
<p>Hindi kailangang pastor o Sunday School teacher ka para maturuan ang anak mo ng Biblia. Ang kailangan lang ay kaunting oras, isang Biblia, at pusong handang makinig. Ito ang simpleng family Bible time na kaya sa loob ng 15 minuto, kahit pagod ka galing trabaho.</p>

<h2>Ang 15-minute family Bible time</h2>
<table>
<thead><tr><th>Bahagi</th><th>Oras</th><th>Gagawin</th></tr></thead>
<tbody>
<tr><td>Kanta</td><td>2 minuto</td><td>Isang maikling praise song na alam ng mga bata. Puwedeng pareho buong linggo.</td></tr>
<tr><td>Kuwento</td><td>4 minuto</td><td>Basahin o ikuwento ang isang Bible story. Gumamit ng larawan para makita ng bata ang nangyayari.</td></tr>
<tr><td>Tanong</td><td>3 minuto</td><td>Tatlong tanong: Ano ang nangyari? Ano ang ipinakita ng Diyos? Paano natin ito gagawin ngayong linggo?</td></tr>
<tr><td>Memory verse</td><td>2 minuto</td><td>Isang maikling verse na uulit-ulitin buong linggo.</td></tr>
<tr><td>Dasal</td><td>2 minuto</td><td>Hayaang magdasal ang mga bata, kahit maikli. Ipagdasal ang isa’t isa.</td></tr>
<tr><td>Laro (optional)</td><td>2 minuto o higit pa</td><td>Isang mabilis na review game, o ilang minuto sa isang Bible game bilang reward.</td></tr>
</tbody>
</table>

<h2>Iangkop ayon sa edad</h2>
<table>
<thead><tr><th>Edad</th><th>Ano ang gumagana</th></tr></thead>
<tbody>
<tr><td>3–5 taon</td><td>Maikling kuwento, maraming larawan, kanta na may actions. Isang salita o maikling linya lang ang memory verse.</td></tr>
<tr><td>6–9 taon</td><td>Hayaan silang magbasa ng isang verse. Ipa-drawing ang kuwento. Simpleng tanong na “Ano ang gagawin mo?”</td></tr>
<tr><td>10–12 taon</td><td>Sila na ang magbasa ng buong talata. Magtanong ng “Bakit kaya?” Hayaan silang magturo sa nakababatang kapatid.</td></tr>
<tr><td>Teens</td><td>Pag-usapan ang tunay na sitwasyon: barkada, social media, pag-aaral. Makinig nang higit kaysa magsalita.</td></tr>
</tbody>
</table>

<h2>Halimbawang plano para sa isang linggo</h2>
<p>Pumili ng isang kuwento para sa buong linggo, para mas tumatak:</p>
<ul>
<li><b>Lunes:</b> Basahin ang kuwento ni David at Goliath (1 Samuel 17). Ipakita ang larawan.</li>
<li><b>Martes:</b> Ikuwento ulit ng bata sa sarili niyang salita.</li>
<li><b>Miyerkules:</b> Pag-usapan: Ano ang “Goliath” sa buhay mo ngayon? Takot sa exam? Bullying?</li>
<li><b>Huwebes:</b> Ipa-drawing o i-act out ang kuwento.</li>
<li><b>Biyernes:</b> Review game at memory verse challenge.</li>
<li><b>Sabado:</b> Ilang minuto ng Bible game bilang reward, at pagdasal para sa susunod na linggo.</li>
</ul>

<div class="vq">“At ang mga salitang ito, na aking iniuutos sa iyo sa araw na ito, ay sasa iyong puso; at iyong ituturo ng buong sikap sa iyong mga anak.”<cite>Deuteronomio 6:6–7, Ang Biblia (1905)</cite></div>

<h2>Tungkol sa screen time</h2>
<p>Ang Bible games ay magandang paraan para ma-excite ang bata, pero dapat katulong lang sila, hindi kapalit ng kuwentuhan ng pamilya. Ilang praktikal na paalala:</p>
<ul>
<li>Gawing reward ang laro pagkatapos ng Bible time, hindi bago.</li>
<li>Maglagay ng malinaw na oras, halimbawa 15 hanggang 20 minuto.</li>
<li>Maglaro kasama ang bata paminsan-minsan at pag-usapan ang kuwento sa laro.</li>
<li>Kung may leaderboard, ipagamit ang palayaw o first name lang, hindi buong pangalan.</li>
</ul>

<h2>Kapag hindi nangyari araw-araw</h2>
<p>Normal na may araw na makakalimutan o hindi kakayanin. Huwag sumuko. Mas mahalaga ang pagbabalik kaysa ang perpektong record. Kahit tatlong beses sa isang linggo, malaki na ang maitutulong nito sa pananampalataya ng anak mo.</p>

<h2>Libreng materials na magagamit mo</h2>
<ul>
<li><a href="https://agapay.dunong.org/bible-illustrations/">Bible Illustrations</a> sa Dunong Agapay: makukulay na larawan ng Bible stories, may verse at maikling kuwento sa English o Tagalog.</li>
<li><a href="https://laro.dunong.org/">Dunong Laro</a>: libreng Bible games tulad ng The Shepherd Squad: Road to Zion.</li>
<li><a href="https://basa.dunong.org/">Dunong Basa</a>: kung gusto mo ring sanayin ang pagbasa ng anak mo gamit ang mga kuwento ng Biblia.</li>
</ul>
'''

for g in GUIDES:
    write(f"/gabay/{g['slug']}/", guide_page(g, BODIES[g["slug"]]))

# ---------------- Tungkol ----------------
about_ld = {"@context": "https://schema.org", "@type": "AboutPage", "name": "Tungkol sa Dunong", "url": BASE + "/tungkol/"}
strand_rows = "".join(f'<li><a href="{s["url"]}"><b>{s["emo"]} {s["name"]}</b></a> ({s["host"]}): {esc(s["tag"])} {esc(s["desc"])}</li>' for s in STRANDS)
about = head("Tungkol sa Dunong: Bakit Namin Ito Ginawa",
             "Ano ang Dunong, bakit ilawang langis ang logo, para kanino ang Balitang Panalo, Dunong Basa, Dunong Agapay, Dunong Presyo, Dunong Laro, Dunong Bantay at Dunong Asenso, at ang mga prinsipyong sinusunod namin.",
             "/tungkol/", [about_ld], alt="/en/about/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/">Dunong</a> › Tungkol</p>
<h1>Tungkol sa Dunong</h1><p>Libreng tools, games, reading practice at good news, nakaugat sa Biblia at ginawa para sa mga Pilipino.</p></div></section>
<main><div class="wrap"><article>
<h2>Ano ang Dunong?</h2>
<p>Ang <b>Dunong</b> ay pamilya ng mga libreng website para sa mga Pilipinong bata, kabataan, pamilya, teachers at churches. Ang “dunong” ay salitang Tagalog para sa karunungan, at iyon ang gusto naming maibahagi: praktikal na karunungan para sa araw-araw, at karunungang nagmumula sa Diyos.</p>

<h2>Bakit ilawang langis ang logo?</h2>
<p>Ang logo namin ay isang sinaunang ilawang langis (oil lamp), ang uri ng ilawan na ginagamit noong panahon ng Biblia. Sa Biblia, ang ilawan ay larawan ng Salita ng Diyos na nagbibigay-liwanag sa ating landas, at ng karunungang nanggagaling sa Kaniya.</p>
<div class="vq">“Ang salita mo'y ilawan sa aking mga paa, at liwanag sa aking landas.”<cite>Awit 119:105, Ang Biblia (1905)</cite></div>
<div class="vq">“Sapagka't ang Panginoon ay nagbibigay ng karunungan, sa kaniyang bibig nanggagaling ang kaalaman at kaunawaan.”<cite>Kawikaan 2:6, Ang Biblia (1905)</cite></div>

<h2>Ang mga bahagi ng Dunong</h2>
<ul>{strand_rows}</ul>

<h2>Para kanino ito?</h2>
<ul>
<li><b>Mga bata at kabataan</b> na gustong matuto at lumago, lalo na sa mga komunidad na kulang sa resources.</li>
<li><b>Magulang, tutors at teachers</b> na naghahanap ng simple at libreng materials.</li>
<li><b>Maliliit na negosyante at manggagawa</b> na gustong maayos ang presyo, sahod at utang.</li>
<li><b>Pastor at church volunteers</b>, lalo na sa maliit na church kung saan iilan lang ang gumagawa ng lahat.</li>
<li><b>Bawat Pilipino</b> na gustong makabasa ng mabuting balita na may maaasahang source.</li>
</ul>

<h2>Ang mga prinsipyong sinusunod namin</h2>
<ul>
<li><b>Libre at walang sign-up.</b> Hindi mo kailangang gumawa ng account o tandaan ang password.</li>
<li><b>Simple.</b> Ginawa para sa phone at para sa taong hindi techie.</li>
<li><b>Maingat sa data.</b> Hangga’t maaari, nananatili sa device mo ang tina-type mo. Tingnan ang <a href="/privacy/">Privacy</a> page.</li>
<li><b>Tapat at may source.</b> Ang balita sa Balitang Panalo ay galing sa official at mapagkakatiwalaang sources, at politically neutral.</li>
<li><b>Nakaugat sa Biblia.</b> Ang mga aral at kuwento ay batay sa Salita ng Diyos.</li>
</ul>

<h2>Sino ang gumagawa ng Dunong?</h2>
<p>Ang Dunong ay personal na proyekto ng isang Pilipinong pastor na naglilingkod sa mga bata at pamilya sa urban poor na komunidad. Nagsimula ito sa pangangailangan sa sariling ministry: reading practice para sa mga bata, at mga tool na magpapagaan sa trabaho ng church. Ngayon, bukas na ito para sa lahat.</p>

<h2>Makipag-ugnayan</h2>
<p>May suggestion, nakitang mali, o gustong gamitin ang Dunong sa church o school ninyo? <a href="/feedback/">Sabihin sa amin dito</a>, mag-email sa <a href="mailto:dunong.org@gmail.com">dunong.org@gmail.com</a>, o mag-message sa <a href="https://www.facebook.com/profile.php?id=61597358663423" rel="noopener">Dunong Facebook page</a>. Malugod naming tinatanggap ang feedback, lalo na mula sa mga teacher at pastor na gumagamit ng tools.</p>
</article></div></main>
''' + foot()
write("/tungkol/", about)

# ---------------- Privacy ----------------
priv = head("Privacy Policy ng Dunong (dunong.org)",
            "Paano hinahawakan ng dunong.org ang impormasyon mo: walang account, walang cookies sa main site, at paano ito naiiba sa bawat Dunong site.",
            "/privacy/", alt="/en/privacy/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/">Dunong</a> › Privacy</p>
<h1>Privacy Policy</h1><p>Paano namin hinahawakan ang impormasyon mo sa dunong.org.</p><p class="meta">Huling update: {UPDATED_TL}</p></div></section>
<main><div class="wrap"><article>
<h2>Maikling buod</h2>
<ul>
<li>Walang account, sign-up o login sa dunong.org.</li>
<li>Walang form dito na humihingi ng personal na impormasyon.</li>
<li>Hindi kami naglalagay ng sariling cookies o tracking sa dunong.org sa ngayon.</li>
</ul>

<h2>Anong impormasyon ang maaaring makolekta</h2>
<p><b>Hosting.</b> Naka-host ang dunong.org sa GitHub Pages, at dumadaan ang domain sa Cloudflare. Gaya ng halos lahat ng website, maaaring awtomatikong mag-log ang mga serbisyong ito ng teknikal na impormasyon tulad ng IP address at uri ng browser para sa seguridad at operasyon. Sakop ito ng privacy policies ng GitHub at Cloudflare.</p>
<p><b>Fonts.</b> Gumagamit ang site ng Google Fonts para sa font na “Outfit.” Kapag binuksan mo ang page, kinukuha ng browser mo ang font mula sa servers ng Google.</p>
<p><b>Pinili mong wika.</b> Kapag pumili ka ng Tagalog o English sa language switch, tinatandaan ito ng browser mo sa device mo, para sa parehong wika bubukas ang susunod na page. Hindi ito ipinapadala sa amin.</p>

<h2>Ang ibang Dunong sites</h2>
<p>May sariling privacy page ang bawat site sa pamilya ng Dunong, dahil iba-iba ang ginagawa nila. Halimbawa, ang ilang tools sa Dunong Agapay ay nagtatabi ng tina-type mo sa device mo lang, at ang leaderboard sa Dunong Laro ay nagpapakita ng pangalang inilagay ng manlalaro. Basahin ang privacy page ng site na ginagamit mo:</p>
<ul>
<li><a href="https://balita.dunong.org/privacy.html">Balitang Panalo</a></li>
<li><a href="https://agapay.dunong.org/privacy/">Dunong Agapay</a></li>
<li><a href="https://basa.dunong.org/privacy/">Dunong Basa</a></li>
<li><a href="https://laro.dunong.org/privacy/">Dunong Laro</a></li>
<li><a href="https://bantay.dunong.org/tungkol">Dunong Bantay</a></li>
<li><a href="https://asenso.dunong.org/privacy/">Dunong Asenso</a></li>
</ul>

<h2>Advertising</h2>
<p>Sa hinaharap, maaari kaming maglagay ng ads (halimbawa, Google AdSense) para masuportahan ang paggawa ng libreng tools. Kung mangyari ito, maaaring gumamit ang Google at ang partners nito ng cookies para magpakita ng ads. Ia-update namin ang page na ito bago o kasabay ng paglalagay ng ads, at ipapaliwanag kung paano mo ito makokontrol.</p>

<h2>Mga bata</h2>
<p>Marami sa gumagamit ng Dunong ay mga bata at kanilang magulang o teacher. Hindi kami sadyang nangongolekta ng personal na impormasyon mula sa mga bata sa dunong.org. Hinihikayat namin ang magulang at teacher na gabayan ang mga bata habang gumagamit ng internet.</p>

<h2>Mga pagbabago</h2>
<p>Kapag may binago kami sa policy na ito, ia-update namin ang petsa sa itaas.</p>

<h2>Makipag-ugnayan</h2>
<p>May tanong tungkol sa privacy? Mag-message sa <a href="https://www.facebook.com/profile.php?id=61597358663423" rel="noopener">Dunong Facebook page</a>.</p>
</article></div></main>
''' + foot()
write("/privacy/", priv)

# ---------------- 404 ----------------
nf = head("Hindi makita ang page | Dunong", "Hindi namin makita ang page na hinahanap mo.", "/404.html").replace(
    '<link rel="canonical" href="https://dunong.org/404.html">', '<meta name="robots" content="noindex">') + f'''<section class="pghero"><div class="in"><h1>Hindi namin makita ang page na ito</h1><p>Baka nalipat o mali ang link. Narito ang mga Dunong site:</p><p lang="en" style="margin-top:6px;font-size:16px">Page not found. <a href="/en/" style="color:var(--tq)">Go to the English home page ›</a></p></div></section>
<main><div class="wrap"><ul class="fam">{fam_list()}</ul><p style="margin-top:20px"><a href="/">Bumalik sa dunong.org ›</a></p></div></main>
''' + foot()
with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
    f.write(nf)

# English pages (/en/) live in build_en.py and share this script's helpers and data.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_en.py"), encoding="utf-8").read())

# Search page (/hanap/) for every Dunong site; its index is hanap/index.json (scripts/search_index.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanap.py"), encoding="utf-8").read())

# Feedback page (/feedback/, /en/feedback/) linked from every Dunong site
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.py"), encoding="utf-8").read())

# ---------------- sitemap / robots ----------------
paths = ["/", "/gabay/", "/tungkol/", "/privacy/"] + [f"/gabay/{g['slug']}/" for g in GUIDES] + EN_PATHS + FEEDBACK_PATHS
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"  <url><loc>{BASE}{p}</loc><lastmod>{HOME_UPDATED if p in ('/', '/en/', '/gabay/', '/en/guides/', '/tungkol/', '/en/about/') else UPDATED}</lastmod></url>\n" for p in paths) + "</urlset>\n"
open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("built", len(paths), "pages")

# Follow strip (Dunong's social channels) under the header on every page; channels live in assets/follow.js
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dunong_follow
print("follow strip:", dunong_follow.apply_all(OUT, "dunong"), "pages updated")
