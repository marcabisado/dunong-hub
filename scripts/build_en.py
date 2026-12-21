# English pages for dunong.org, served under /en/.
# Run through build.py (it exec()s this file), so head(), foot(), write(), esc(), STRANDS, GUIDES, S,
# BASE, UPDATED and the JSON-LD objects are already defined.

UPDATED_EN = "December 5, 2026"

STRANDS_EN = {
    "balita": dict(tag="Good news for every Filipino, every day.",
                   desc="Good news from official government, LGU and news pages, written in simple Taglish. Always sourced, never political.",
                   items=["This week's top 10 good news", "Guide to benefits, aid and free services", "Calendar of holidays and long weekends",
                          "Board exam results: lists of passers and schedules"],
                   go="Read the good news"),
    "basa": dict(tag="Bible-based reading practice for kids.",
                 desc="Helps children read faster and better using stories and verses from the Bible, set in a Filipino context, and learn to read music notes. For tutors, teachers and parents.",
                 apps=[("Bihasa", "Read faster and better with stories from the Bible. 48 lessons for Grades 1–6, works without internet.", "https://basa.dunong.org/bihasa/", "Open Bihasa"),
                       ("How to Read Music Notes", "An 8-week course for first-timers: read notes, play the piano and sing from a hymn sheet.", "https://basa.dunong.org/nota/", "Open the guide")],
                 items=[],
                 go="Start reading"),
    "agapay": dict(tag="Free tools for churches, schools and other organizations.",
                   desc="From songs, sermons and sound to the church TV, greeting cards, certificates, wedding papers and the worship team schedule. No sign-up, no account, no password to remember.",
                   items=["Awitan: lyrics and chords app for the worship team", "Awitan Presenter: lyrics on the church TV and livestream",
                          "Pangaral: Bible verse slides from your sermon", "Tunog: a sound coach for the worship team on your phone",
                          "Takda: worship team schedule", "Pagbati: birthday and anniversary cards for members", "Certificate Maker", "ID Maker",
                          "CRASM Document Maker: a pastor's papers to solemnize marriages",
                          "Affidavit of Change of Venue: weddings outside a church",
                          "Registration Form with QR code", "Raffle Draw for the church TV", "Bible Illustrations for kids"],
                   go="Open the tools"),
    "laro": dict(tag="Free Bible games for children and youth.",
                 desc="Games with lessons from the Bible, on phone, tablet or computer, plus games for a whole church group on the projector. No sign-up, with a leaderboard for VBS and Sunday School.",
                 items=["Shepherd Squad: Road to Zion", "Shepherd Squad: Training Camp (crossword, word search, maze and more)",
                        "Shepherd Squad: Tactics (Bible strategy game)", "Bible Bakbakan: a Family Feud-style survey game",
                        "Bible Quiz Bee on the projector", "Bible Climb: a Millionaire-style Bible quiz",
                        "Bible Henyo: a Pinoy Henyo-style guessing game", "Bible Sino Ako?: a clue-by-clue guessing game",
                        "Bible Pa-Quiz: Bible quiz posts for your FB group",
                        "Guides for parents and teachers"],
                 go="Play now"),
    "bantay": dict(tag="Free guides against scams.", url="https://bantay.dunong.org/en/",
                   desc="Plain explanations of common scams in the Philippines: how they work, how to spot them, and what to do. In English and Taglish.",
                   items=[("Got scammed? Step-by-step help", "https://bantay.dunong.org/en/scammed"),
                          ("OTP and MPIN scams", "https://bantay.dunong.org/en/guides/otp-mpin-scam"),
                          ("Task scams and fake online jobs", "https://bantay.dunong.org/en/guides/task-job-scam"),
                          ("Parcel, loan app and love scams, fake aid and more", "https://bantay.dunong.org/en/guides/"),
                          ("Where to report a scam (1326)", "https://bantay.dunong.org/en/report")],
                   go="Read the guides"),
    "damayan": dict(tag="Free help for grieving families.",
                    desc="One link for the wake: the schedule, directions, condolences and abuloy that goes straight to the family's GCash or Maya. Plus guides on DSWD burial assistance, death benefits and papers. Free, no app, no account.",
                    items=["Akay: a free wake and abuloy page",
                           ("How to apply for DSWD burial assistance (AICS)", "https://damayan.dunong.org/guides/en/dswd-burial-assistance/"),
                           ("SSS, GSIS and Pag-IBIG: funeral and death benefits", "https://damayan.dunong.org/guides/en/sss-gsis-pagibig-death-benefits/"),
                           ("Guides on costs, papers and the wake program", "https://damayan.dunong.org/guides/en/")],
                    go="Open Damayan"),
    "presyo": dict(tag="Free tools to know the price.",
                   desc="See how much things cost, where it is cheaper before you buy or travel, and whether you are being charged right. Gas prices, commute routes and fares, ₱20 rice, padala fees and official government document fees. No sign-up.",
                   items=["Krudo: where gas is cheapest right now",
                          ("Commute Mo: routes and fares by jeep, bus, LRT and MRT", "https://presyo.dunong.org/en/commute/"),
                          "₱20 Rice: do you qualify and how much will you save?",
                          "Padala Check: where is it cheapest to send money?", "Document Fees: what should government papers cost?",
                          ("Guides on gas, rice, padala and documents", "https://presyo.dunong.org/en/guides/")],
                   go="Open Presyo"),
    "asenso": dict(tag="Free tools for small business, pay and money.",
                   desc="For sari-sari stores, carinderias, home bakers and every Filipino worker: a POS, product costing, take-home pay and the true cost of loans. Free, with no sign-up.",
                   items=["Sahod: take-home pay and 13th month pay calculator", "Hiram: the true cost of online, SSS and Pag-IBIG loans",
                          "Tinda: free POS for sari-sari stores and carinderias (Beta)", "Puhunan: food product costing and pricing (Beta)",
                          ("Guides on business, pay, SSS, Pag-IBIG and loans", "https://asenso.dunong.org/guides/en/")],
                   go="Open Asenso"),
}


def en_strand(s):
    e = STRANDS_EN[s["key"]]
    items = [t if isinstance(t, tuple) else (t, u) for t, (_, u) in zip(e["items"], s["items"])]
    return dict(s, tag=e["tag"], desc=e["desc"], go=e["go"], url=e.get("url", s["url"]), items=items, apps=e.get("apps", s.get("apps", [])))


SE = [en_strand(s) for s in STRANDS]
SEK = {s["key"]: s for s in SE}

GUIDES_EN = {
    "libreng-tools-para-sa-maliit-na-church": dict(
        title="Free Digital Tools for Small Churches: A Pastor's Guide",
        short="Free digital tools for small churches",
        desc="How to use free tools for certificates, IDs, registration, raffles and sermon slides, even when you do everything at church yourself. Includes a year-round calendar.",
        blurb="Certificates, IDs, registration, raffles and sermon slides, even if you do it all yourself. With a calendar for the whole year."),
    "paano-turuan-magbasa-ang-bata-sa-bahay": dict(
        title="How to Teach Your Child to Read at Home: 15 Minutes a Day",
        short="How to teach your child to read at home",
        desc="A simple 15-minute routine to help Grade 1 to Grade 6 children read faster and better at home, using repeated reading and stories from the Bible.",
        blurb="A simple routine for Grades 1 to 6: warm-up, read-aloud, reading together and repeated reading."),
    "paano-malaman-kung-totoo-ang-balita": dict(
        title="How to Tell If News Is True: 7 Questions Before You Share",
        short="How to tell if news is true",
        desc="Seven simple questions to check whether a news story or post is true before you share it, and how to avoid aid scams and fake announcements.",
        blurb="Seven questions before you share, and how to avoid fake aid announcements and scams."),
    "paano-turuan-ang-bata-ng-biblia-sa-bahay": dict(
        title="How to Teach Your Child the Bible at Home: Family Bible Time",
        short="How to teach your child the Bible at home",
        desc="A 15-minute family Bible time any parent can do: song, story, questions, memory verse, prayer and a game. With tips by age and a weekly plan.",
        blurb="Song, story, questions, memory verse, prayer and a game in 15 minutes, with tips by age."),
}
for g in GUIDES:
    g["en"] = GUIDES_EN[g["slug"]]

EN_PATHS = ["/en/", "/en/guides/", "/en/about/", "/en/privacy/"] + [f"/en/guides/{g['en_slug']}/" for g in GUIDES]

ORG_EN = dict(ORG, description="Free Bible-inspired tools, games, reading practice and good news for Filipinos.")
SITE_EN = dict(SITE, url=BASE + "/en/", inLanguage="en")


def en_strand_card(s):
    return strand_card(s)


def en_guide_cards():
    return "".join(f'<a class="card" href="/en/guides/{g["en_slug"]}/"><h3>{esc(g["en"]["short"])}</h3><p>{esc(g["en"]["blurb"])}</p><span class="go">Read ›</span></a>' for g in GUIDES)


TAGLISH_NOTE = ('<div class="box"><p><b>A note on language:</b> Most Dunong sites are written in Taglish (Tagalog mixed with English), '
                'the way many Filipinos talk every day. Dunong Agapay, Dunong Laro, Dunong Bantay and Dunong Asenso also have English versions.</p></div>')

# ---------------- Home ----------------
home_en = head("Dunong: Free Tools, Bible Games and Good News for Filipinos",
               "Free good news, Bible-based reading practice, church tools, help for grieving families, prices and commute fares, Bible games, scam guides and money tools for every Filipino, all in one place. No sign-up needed.",
               "/en/", [ORG_EN, SITE_EN], lang="en", alt="/") + f'''<section class="hero"><div class="hero-in">
<img class="hero-logo" src="/assets/logo-480.jpg" alt="Dunong logo: a turquoise ancient oil lamp with a flame" width="240" height="240">
<div class="hero-txt"><small>DUNONG</small>
<h1>Wisdom and light for every Filipino</h1>
<p>Free good news, reading practice, church tools, help for grieving families, prices and commute fares, Bible games, guides against scams and tools for business and money, all in one family. Everything works on phone, tablet and computer, with no sign-up needed.</p>
<p class="verse">“Those who are wise will shine.”<cite>Inspired by Daniel 12:3</cite></p>
<form class="hero-q" action="/hanap/" method="get" role="search"><input type="hidden" name="l" value="en"><input name="q" type="search" placeholder="Find a tool or guide: certificate, raffle, scam…" aria-label="Search Dunong" enterkeyhint="search"><button type="submit">Search</button></form>
</div></div></section>
<main class="lift"><div class="wrap">
<div class="grid two" id="sites">
{"".join(en_strand_card(s) for s in SE)}
</div>

<section class="sec" aria-labelledby="h-ano">
<h2 id="h-ano">What is Dunong?</h2>
<p class="lead">“Dunong” is the Tagalog word for wisdom. We made Dunong so families, teachers, tutors and churches can use tools and materials that are usually paid or hard to use. Every site makes the same promise:</p>
<div class="values">
<div><b>Free</b><span>All tools, games and lessons cost nothing.</span></div>
<div><b>No sign-up</b><span>Just open it and use it. No account or password to remember.</span></div>
<div><b>Made for phones</b><span>Built for phone, tablet and computer, even on slow internet.</span></div>
<div><b>Rooted in the Bible</b><span>Lessons and stories grow out of the Word of God.</span></div>
<div><b>For Filipinos</b><span>Taglish and a Filipino setting, so it is easy to understand.</span></div>
</div>
{TAGLISH_NOTE}
<p style="margin-top:16px"><a href="/en/about/">Read more about Dunong ›</a></p>
</section>

<section class="sec" aria-labelledby="h-gabay">
<h2 id="h-gabay">Guides</h2>
<p class="lead">Practical guides for parents, teachers, tutors and pastors.</p>
<div class="grid two">{en_guide_cards()}</div>
<p style="margin-top:16px"><a href="/en/guides/">See all guides ›</a></p>
</section>
</div></main>
''' + foot("en")
write("/en/", home_en)

# ---------------- Guides index ----------------
others_en = "".join(
    f'<a class="card" href="{u}" style="border-left:5px solid {S[k]["c"]}"><h3>{S[k]["emo"]} {t}</h3><p>{d}</p><span class="go">View ›</span></a>'
    for k, t, u, d in [
        ("balita", "Balitang Panalo guides", "https://balita.dunong.org/gabay/", "How to claim government benefits, aid and free services (in Taglish)."),
        ("agapay", "Dunong Agapay guides", "https://agapay.dunong.org/guides/", "Awitan, Awitan Presenter and Pangaral, lyrics on the livestream, sermon slides, online registration, Christmas raffles and certificate wording."),
        ("laro", "Dunong Laro guides", "https://laro.dunong.org/guides/", "How to play Shepherd Squad, run a Bible quiz bee or Bible Family Feud, and use the games in VBS and Sunday School."),
        ("bantay", "Dunong Bantay guides", "https://bantay.dunong.org/en/guides/", "OTP scams, task scams, parcel scams, loan apps, fake aid and more, and where to report them."),
        ("asenso", "Dunong Asenso guides", "https://asenso.dunong.org/guides/en/", "13th month pay, salary deductions, SSS and Pag-IBIG loans, online lending apps, food costing and running a sari-sari store."),
    ])
idx_ld_en = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Dunong Guides", "url": BASE + "/en/guides/", "inLanguage": "en",
             "hasPart": [{"@type": "Article", "headline": g["en"]["title"], "url": f"{BASE}/en/guides/{g['en_slug']}/"} for g in GUIDES]}
gidx_en = head("Dunong Guides: Help for Parents, Teachers and Pastors",
               "Practical guides: teaching reading at home, family Bible time, checking whether news is true, and free tools for small churches.",
               "/en/guides/", [idx_ld_en], lang="en", alt="/gabay/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/en/">Dunong</a> › Guides</p>
<h1>Guides</h1><p>Practical guides for parents, teachers, tutors and pastors.</p></div></section>
<main><div class="wrap">
<section class="sec" style="margin-top:36px"><div class="grid two">{en_guide_cards()}</div></section>
<section class="sec"><h2>More guides on each site</h2><p class="lead">Each Dunong site also has its own guides for its tools and content.</p><div class="grid">{others_en}</div></section>
</div></main>
''' + foot("en")
write("/en/guides/", gidx_en)


# ---------------- Guide pages ----------------
def en_guide_page(g, body):
    s = SEK[g["strand"]]
    e = g["en"]
    url = f"{BASE}/en/guides/{g['en_slug']}/"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": e["title"], "description": e["desc"],
          "inLanguage": "en", "datePublished": UPDATED, "dateModified": UPDATED,
          "author": {"@type": "Organization", "name": "Dunong", "url": BASE + "/"},
          "publisher": {"@type": "Organization", "name": "Dunong", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}},
          "mainEntityOfPage": url}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Dunong", "item": BASE + "/en/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": BASE + "/en/guides/"},
        {"@type": "ListItem", "position": 3, "name": e["short"], "item": url}]}
    more = "".join(f'<a class="card" href="/en/guides/{o["en_slug"]}/"><h3>{esc(o["en"]["short"])}</h3><p>{esc(o["en"]["blurb"])}</p></a>' for o in GUIDES if o is not g)
    return head(e["title"], e["desc"], f"/en/guides/{g['en_slug']}/", [ld, bc], "article", lang="en", alt=f"/gabay/{g['slug']}/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/en/">Dunong</a> › <a href="/en/guides/">Guides</a></p>
<h1>{esc(e["title"])}</h1><p>{esc(e["desc"])}</p><p class="meta">Last updated: {UPDATED_EN}</p></div></section>
<main><div class="wrap"><article>
{body}
<div class="box" style="border-left:5px solid {s["c"]}"><p><b>{s["emo"]} Related site: {s["name"]}</b><br>{esc(s["tag"])} <a href="{s["url"]}">Go to {s["host"]} ›</a></p></div>
</article>
<section class="more"><h2 style="font-size:22px;margin:0 0 12px">More guides</h2><div class="grid">{more}</div></section>
</div></main>
''' + foot("en")


BODIES_EN = {}
BODIES_EN["libreng-tools-para-sa-maliit-na-church"] = '''
<p>In many small churches in the Philippines, one pastor does almost everything: preaching, teaching the Bible class, organizing VBS, making certificates, and sometimes even running the TV during the Sunday service. This guide is for you if that sounds like your church. We'll show you how to save time with free digital tools, even if all you have is a phone.</p>

<h2>What to look for in a church tool</h2>
<p>Not every “free” app really suits a small church. Before using any tool, check these five things:</p>
<ol>
<li><b>Truly free.</b> No “free trial” that suddenly starts charging, and no watermark you can't remove.</li>
<li><b>No account or password.</b> Passwords get forgotten, especially for a tool you use only once a year (like a certificate maker at VBS). It's better if you can just open it and use it.</li>
<li><b>Works on a phone.</b> Not every pastor has a laptop. It should be comfortable to use on a small screen.</li>
<li><b>Doesn't collect data it doesn't need.</b> Especially when it holds children's names and details, choose a tool that keeps the data on your device or in your own Google account.</li>
<li><b>Easy to print.</b> Most church output still gets printed: certificates, IDs, attendance sheets. Check that it handles short bond, long bond (8.5 × 13) or A4.</li>
</ol>

<h2>Common church tasks and the tool for each</h2>
<table>
<thead><tr><th>Task</th><th>Free tool</th><th>Why it saves time</th></tr></thead>
<tbody>
<tr><td>Certificates (baptism, VBS, graduation, appreciation)</td><td><a href="https://agapay.dunong.org/certificate/">Certificate Maker</a></td><td>Type the list of names once, and you get one certificate for each person.</td></tr>
<tr><td>Name IDs for VBS, camp and Sunday School</td><td><a href="https://agapay.dunong.org/id/">ID Maker</a></td><td>Many IDs on one page, with cut lines and your church logo.</td></tr>
<tr><td>Event registration</td><td><a href="https://agapay.dunong.org/register/">Registration Form with QR code</a></td><td>Just post the link or QR code; sign-ups go straight into your own Google Sheet.</td></tr>
<tr><td>Christmas party raffle</td><td><a href="https://agapay.dunong.org/raffle/">Raffle Draw</a></td><td>Fair and random, full screen on the TV, and can run adults, youth and children at the same time.</td></tr>
<tr><td>Bible verses on the TV during preaching</td><td><a href="https://agapay.dunong.org/sermon-slides/">Sermon Verse Slides</a></td><td>Upload your sermon and every verse automatically gets a slide.</td></tr>
<tr><td>Pictures for Sunday School</td><td><a href="https://agapay.dunong.org/bible-illustrations/">Bible Illustrations</a></td><td>Ready to print or show on the TV, with a verse and a short story.</td></tr>
<tr><td>Attendance and lists</td><td><a href="https://agapay.dunong.org/templates/">Google Sheets Templates</a></td><td>Make your own copy in one click; the columns match the other tools.</td></tr>
</tbody>
</table>

<h2>Calendar: when you'll need each tool</h2>
<p>It's easier when you know ahead of time when you'll use each tool. Here is how the year usually runs in many churches:</p>
<ul>
<li><b>Every week:</b> Sermon Verse Slides for the Sunday service; Bible Illustrations for Sunday School.</li>
<li><b>March to April:</b> Open VBS registration with a QR code. The earlier you know how many kids are coming, the easier it is to prepare materials and food.</li>
<li><b>April to May (VBS):</b> IDs on the first day, attendance every day, and certificates at the closing program.</li>
<li><b>When there's a baptism or child dedication:</b> Certificate Maker with a ready template.</li>
<li><b>Bible class graduation:</b> Certificates and, if you like, appreciation certificates for the teachers.</li>
<li><b>December:</b> Registration for the Christmas party, and the Raffle Draw on the TV.</li>
</ul>

<h2>Three tips so you're not doing it alone</h2>
<h3>1. Train one volunteer</h3>
<p>Because no account is needed, the work is easy to hand over. Show a youth or a member how to use the tool once. Next time, they can make the certificates or run the raffle.</p>
<h3>2. One list, many uses</h3>
<p>The list of names from registration can be reused for IDs, attendance, certificates and the raffle. Get the spelling of names right from the start so you don't have to keep correcting them.</p>
<h3>3. Protect children's information</h3>
<p>Collect only the information you really need: name, age, parent and contact number, plus allergies if food is served. Don't post the full list publicly, and ask parents' permission before posting photos of their children.</p>

<div class="box"><p><b>Remember:</b> A tool is only a helper. The most important part of ministry is the time you give to people. The more time you save on paperwork, the more time you have for visiting, teaching and praying.</p></div>
'''

BODIES_EN["paano-turuan-magbasa-ang-bata-sa-bahay"] = '''
<p>Many elementary-school children can already read words but are still slow, choppy, or don't understand what they read. You don't need an expensive tutor to help them. In 15 minutes a day, a parent, older sibling or volunteer tutor can make a big difference. Here is a simple routine you can follow.</p>

<h2>Why reading speed and accuracy matter</h2>
<p>When a child reads slowly, all their effort goes into decoding each word, leaving nothing for understanding the story. When reading becomes lighter and smoother (this is called <i>reading fluency</i>), they understand more of what they read. So the goal isn't just speed, but reading that is accurate, smooth and expressive.</p>

<h2>Signs your child needs help</h2>
<ul>
<li>They still sound out most words, even ones that come up often.</li>
<li>They don't pause at periods and commas, or they pause far too often.</li>
<li>They can't retell what they just read.</li>
<li>They avoid reading or get frustrated easily.</li>
</ul>

<h2>The 15-minute routine</h2>
<table>
<thead><tr><th>Time</th><th>Activity</th><th>How</th></tr></thead>
<tbody>
<tr><td>3 minutes</td><td>Warm-up</td><td>Read 8 to 10 words that appear often in today's story. Repeat until they can read them quickly.</td></tr>
<tr><td>3 minutes</td><td>You read first</td><td>Read a short paragraph aloud while they follow with a finger. Show how to stop at a period and how to sound like a question at a question mark.</td></tr>
<tr><td>3 minutes</td><td>Read together</td><td>Read it together. Then do “echo reading”: you read one sentence, they repeat it.</td></tr>
<tr><td>4 minutes</td><td>Repeated reading</td><td>They read the same paragraph on their own two or three times. You'll both notice it getting faster and better each time.</td></tr>
<tr><td>2 minutes</td><td>Talk about it</td><td>Ask: Who is in the story? What happened? What's the lesson? What would you do if you were them?</td></tr>
</tbody>
</table>

<h2>How to measure progress</h2>
<p>Once a week, do a “one-minute reading.” Use a passage at their grade level that they haven't read yet. Let them read for one minute, and count the words they read correctly. Write it in a notebook with the date.</p>
<p>What matters is comparing the child with themselves, not with other children. If the number goes up week by week, the routine is working. If it hasn't moved for a long time, try an easier passage first, and talk with their teacher.</p>

<h2>Tips for Filipino families</h2>
<ul>
<li><b>Start in the language they know.</b> If Tagalog or another language is spoken at home, it's easier to learn there first. Reading skills transfer to English more easily once they're strong in their first language.</li>
<li><b>Use familiar stories.</b> Kids enjoy stories with jeepneys, the market, typhoons or fiestas more than places they don't know.</li>
<li><b>Use Bible stories.</b> They're short, have a lesson, and the whole family can talk about them. Two goals in one sitting: reading and growing in faith.</li>
<li><b>Don't shame them.</b> When they make a mistake, wait for them to correct themselves. If they can't, gently say the right word and keep going.</li>
<li><b>Praise the effort.</b> “Great job, you're reading more smoothly now!” helps far more than “You're still so slow.”</li>
<li><b>Same time every day.</b> For example, after dinner. Fifteen minutes every day works better than an hour once a week.</li>
</ul>

<div class="vq">“Train up a child in the way he should go: and when he is old, he will not depart from it.”<cite>Proverbs 22:6, King James Version</cite></div>

<h2>For tutors and church volunteers</h2>
<p>If you help several children at once, use the same routine but group them by level, not by age. A Grade 4 child who still reads slowly may be better suited to Grade 2 materials. Record each child's one-minute reading so you can see who needs extra time.</p>
<p><a href="https://basa.dunong.org/">Dunong Basa</a> was made for exactly this: it has lessons for Grades 1–2, 3–4 and 5–6, a new lesson every week, and stories based on the Bible and set in a Filipino context.</p>
'''

BODIES_EN["paano-malaman-kung-totoo-ang-balita"] = '''
<p>News spreads fast on Facebook, TikTok and group chats, including news that isn't true. There are fake aid announcements, old news being passed around again, and edited screenshots. Before you share, ask these seven questions. It takes a minute, but it can protect you and your family from scams and confusion.</p>

<h2>1. Who is the source?</h2>
<p>Find out where the news really came from. Official government announcements are usually on the official website (often ending in <b>.gov.ph</b>) or on the official, verified Facebook page of the agency or LGU. If it only comes from a page you don't know, or from someone who “just shared it,” be suspicious first.</p>

<h2>2. When was it posted?</h2>
<p>A lot of “new” news turns out to be old. Check the date of the post or article. Last year's aid or enrollment schedule isn't true anymore.</p>

<h2>3. Does the headline match the content?</h2>
<p>Sometimes the headline is shocking but the article itself says something different. Read the whole post before you react or share.</p>

<h2>4. Is it just a screenshot?</h2>
<p>Screenshots are easy to edit. If all you saw was a screenshot of an announcement, look for the original post on the official page. If you can't find it there, it is very likely fake.</p>

<h2>5. Is it too good to be true?</h2>
<p>“Free ₱10,000 for everyone, just click the link!” Scams often look like this. Remember:</p>
<ul>
<li>The government never asks for your <b>OTP</b>, PIN or password.</li>
<li>There is no “processing fee” you must pay to receive aid.</li>
<li>Be careful with links that don't go to an official website.</li>
<li>If in doubt, call or go in person to the barangay, municipal hall or the agency's office.</li>
</ul>

<h2>6. Is anyone else reporting it?</h2>
<p>If the news is true and important, it usually appears in more than one trustworthy source: the official page and well-known news organizations. If only one page is saying it, wait first.</p>

<h2>7. How am I feeling?</h2>
<p>A lot of fake news is designed to make you very angry, scared or excited, so you'll share it right away. When a post stirs up strong feelings, stop and check first.</p>

<div class="box"><p><b>Checklist before you share:</b></p><ol>
<li>I know where it came from.</li><li>The date is recent.</li><li>I read the whole post.</li><li>I saw the original, not just a screenshot.</li><li>It doesn't ask for an OTP, password or payment.</li><li>Another trustworthy source says the same thing.</li><li>It's not just my feelings pushing me to share.</li></ol></div>

<h2>If you already shared something false</h2>
<p>It's normal, and it happens to everyone. Delete the post, or comment that it turned out to be false and add the correct information. If it was in a group chat, tell the group. It's better to correct it than to let it spread further.</p>

<div class="vq">“The simple believeth every word: but the prudent man looketh well to his going.”<cite>Proverbs 14:15, King James Version</cite></div>

<h2>Where to read news with sources</h2>
<p>On <a href="https://balita.dunong.org/">Balitang Panalo</a> (in Taglish), every piece of good news links to where it came from, whether official government pages, LGUs or news sites, so you can check it yourself.</p>
'''

BODIES_EN["paano-turuan-ang-bata-ng-biblia-sa-bahay"] = '''
<p>You don't have to be a pastor or Sunday School teacher to teach your child the Bible. All you need is a little time, a Bible, and a heart ready to listen. Here is a simple family Bible time you can do in 15 minutes, even when you're tired from work.</p>

<h2>The 15-minute family Bible time</h2>
<table>
<thead><tr><th>Part</th><th>Time</th><th>What to do</th></tr></thead>
<tbody>
<tr><td>Song</td><td>2 minutes</td><td>A short praise song the kids know. It can be the same one all week.</td></tr>
<tr><td>Story</td><td>4 minutes</td><td>Read or tell a Bible story. Use a picture so the kids can see what is happening.</td></tr>
<tr><td>Questions</td><td>3 minutes</td><td>Three questions: What happened? What did God show us? How will we live it out this week?</td></tr>
<tr><td>Memory verse</td><td>2 minutes</td><td>One short verse to repeat all week.</td></tr>
<tr><td>Prayer</td><td>2 minutes</td><td>Let the kids pray, even briefly. Pray for one another.</td></tr>
<tr><td>Game (optional)</td><td>2 minutes or more</td><td>A quick review game, or a few minutes of a Bible game as a reward.</td></tr>
</tbody>
</table>

<h2>Adjust it by age</h2>
<table>
<thead><tr><th>Age</th><th>What works</th></tr></thead>
<tbody>
<tr><td>3–5 years</td><td>Short stories, lots of pictures, songs with actions. The memory verse can be just one word or a short line.</td></tr>
<tr><td>6–9 years</td><td>Let them read one verse. Have them draw the story. Ask simple “What would you do?” questions.</td></tr>
<tr><td>10–12 years</td><td>Let them read the whole passage. Ask “Why do you think…?” Let them teach a younger sibling.</td></tr>
<tr><td>Teens</td><td>Talk about real situations: friends, social media, school. Listen more than you talk.</td></tr>
</tbody>
</table>

<h2>Sample plan for one week</h2>
<p>Pick one story for the whole week so it sticks:</p>
<ul>
<li><b>Monday:</b> Read the story of David and Goliath (1 Samuel 17). Show a picture.</li>
<li><b>Tuesday:</b> Have your child retell the story in their own words.</li>
<li><b>Wednesday:</b> Talk about it: What is the “Goliath” in your life right now? Fear of exams? Bullying?</li>
<li><b>Thursday:</b> Have them draw or act out the story.</li>
<li><b>Friday:</b> Review game and memory verse challenge.</li>
<li><b>Saturday:</b> A few minutes of a Bible game as a reward, and prayer for the coming week.</li>
</ul>

<div class="vq">“And these words, which I command thee this day, shall be in thine heart: and thou shalt teach them diligently unto thy children.”<cite>Deuteronomy 6:6–7, King James Version</cite></div>

<h2>About screen time</h2>
<p>Bible games are a great way to get kids excited, but they should be a helper, not a replacement for family conversation. A few practical reminders:</p>
<ul>
<li>Make the game a reward after Bible time, not before.</li>
<li>Set a clear time limit, for example 15 to 20 minutes.</li>
<li>Play with your child now and then and talk about the story in the game.</li>
<li>If there's a leaderboard, have them use a nickname or first name only, not their full name.</li>
</ul>

<h2>When it doesn't happen every day</h2>
<p>Some days you'll forget or won't manage it, and that's normal. Don't give up. Coming back matters more than a perfect record. Even three times a week will do a lot for your child's faith.</p>

<h2>Free materials you can use</h2>
<ul>
<li><a href="https://agapay.dunong.org/bible-illustrations/">Bible Illustrations</a> on Dunong Agapay: colorful pictures of Bible stories, with a verse and a short story in English or Tagalog.</li>
<li><a href="https://laro.dunong.org/">Dunong Laro</a>: free Bible games like The Shepherd Squad: Road to Zion.</li>
<li><a href="https://basa.dunong.org/">Dunong Basa</a>: if you also want to build your child's reading using Bible stories.</li>
</ul>
'''

for g in GUIDES:
    write(f"/en/guides/{g['en_slug']}/", en_guide_page(g, BODIES_EN[g["slug"]]))

# ---------------- About ----------------
about_ld_en = {"@context": "https://schema.org", "@type": "AboutPage", "name": "About Dunong", "url": BASE + "/en/about/", "inLanguage": "en"}
strand_rows_en = "".join(f'<li><a href="{s["url"]}"><b>{s["emo"]} {s["name"]}</b></a> ({s["host"]}): {esc(s["tag"])} {esc(s["desc"])}</li>' for s in SE)
about_en = head("About Dunong: Why We Made It",
                "What Dunong is, why our logo is an oil lamp, who Balitang Panalo, Dunong Basa, Dunong Agapay, Dunong Presyo, Dunong Laro, Dunong Bantay and Dunong Asenso are for, and the principles we follow.",
                "/en/about/", [about_ld_en], lang="en", alt="/tungkol/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/en/">Dunong</a> › About</p>
<h1>About Dunong</h1><p>Free tools, games, reading practice and good news, rooted in the Bible and made for Filipinos.</p></div></section>
<main><div class="wrap"><article>
<h2>What is Dunong?</h2>
<p><b>Dunong</b> is a family of free websites for Filipino children, youth, families, teachers and churches. “Dunong” is the Tagalog word for wisdom, and that is what we want to share: practical wisdom for everyday life, and the wisdom that comes from God.</p>

<h2>Why an oil lamp?</h2>
<p>Our logo is an ancient oil lamp, the kind used in Bible times. In the Bible, the lamp is a picture of God's Word lighting our path, and of the wisdom that comes from Him.</p>
<div class="vq">“Thy word is a lamp unto my feet, and a light unto my path.”<cite>Psalm 119:105, King James Version</cite></div>
<div class="vq">“For the LORD giveth wisdom: out of his mouth cometh knowledge and understanding.”<cite>Proverbs 2:6, King James Version</cite></div>

<h2>The parts of Dunong</h2>
<ul>{strand_rows_en}</ul>
{TAGLISH_NOTE}

<h2>Who is it for?</h2>
<ul>
<li><b>Children and youth</b> who want to learn and grow, especially in communities with few resources.</li>
<li><b>Parents, tutors and teachers</b> looking for simple, free materials.</li>
<li><b>Small business owners and workers</b> who want to get their prices, pay and debts right.</li>
<li><b>Pastors and church volunteers</b>, especially in small churches where a few people do everything.</li>
<li><b>Every Filipino</b> who wants to read good news from reliable sources.</li>
</ul>

<h2>Our principles</h2>
<ul>
<li><b>Free and no sign-up.</b> You don't need to create an account or remember a password.</li>
<li><b>Simple.</b> Made for phones and for people who aren't techie.</li>
<li><b>Careful with data.</b> Wherever possible, what you type stays on your device. See the <a href="/en/privacy/">Privacy</a> page.</li>
<li><b>Honest and sourced.</b> News on Balitang Panalo comes from official, trustworthy sources and is politically neutral.</li>
<li><b>Rooted in the Bible.</b> Lessons and stories are based on the Word of God.</li>
</ul>

<h2>Who makes Dunong?</h2>
<p>Dunong is the personal project of a Filipino pastor who serves children and families in an urban poor community. It began with needs in his own ministry: reading practice for children, and tools to lighten church work. Now it is open to everyone.</p>

<h2>Get in touch</h2>
<p>Have a suggestion, found a mistake, or want to use Dunong in your church or school? <a href="/en/feedback/">Tell us here</a>, email <a href="mailto:dunong.org@gmail.com">dunong.org@gmail.com</a>, or message the <a href="https://www.facebook.com/profile.php?id=61597358663423" rel="noopener">Dunong Facebook page</a>. We welcome feedback, especially from teachers and pastors who use the tools.</p>
</article></div></main>
''' + foot("en")
write("/en/about/", about_en)

# ---------------- Privacy ----------------
priv_en = head("Privacy Policy for Dunong (dunong.org)",
               "How dunong.org handles your information: no accounts, no cookies of our own on the main site, and how each Dunong site differs.",
               "/en/privacy/", lang="en", alt="/privacy/") + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="/en/">Dunong</a> › Privacy</p>
<h1>Privacy Policy</h1><p>How we handle your information on dunong.org.</p><p class="meta">Last updated: {UPDATED_EN}</p></div></section>
<main><div class="wrap"><article>
<h2>Summary</h2>
<ul>
<li>There is no account, sign-up or login on dunong.org.</li>
<li>No form here asks for personal information.</li>
<li>We don't place cookies or tracking of our own on dunong.org at this time.</li>
</ul>

<h2>What information may be collected</h2>
<p><b>Hosting.</b> dunong.org is hosted on GitHub Pages, and the domain runs through Cloudflare. Like almost every website, these services may automatically log technical information such as IP address and browser type for security and operations. This is covered by the privacy policies of GitHub and Cloudflare.</p>
<p><b>Fonts.</b> The site uses Google Fonts for the “Outfit” font. When you open a page, your browser fetches the font from Google's servers.</p>
<p><b>Language choice.</b> When you pick Tagalog or English with the language switch, your browser remembers that choice on your device so the next page opens in the same language. It is never sent to us.</p>

<h2>Other Dunong sites</h2>
<p>Each site in the Dunong family has its own privacy page, because each does different things. For example, some Dunong Agapay tools keep what you type only on your device, and the Dunong Laro leaderboard shows the name a player enters. Read the privacy page of the site you are using:</p>
<ul>
<li><a href="https://balita.dunong.org/privacy.html">Balitang Panalo</a></li>
<li><a href="https://agapay.dunong.org/privacy/">Dunong Agapay</a></li>
<li><a href="https://basa.dunong.org/privacy/">Dunong Basa</a></li>
<li><a href="https://laro.dunong.org/privacy/">Dunong Laro</a></li>
<li><a href="https://bantay.dunong.org/tungkol">Dunong Bantay</a></li>
<li><a href="https://asenso.dunong.org/privacy/">Dunong Asenso</a></li>
</ul>

<h2>Advertising</h2>
<p>In the future, we may show ads (for example, Google AdSense) to support making free tools. If that happens, Google and its partners may use cookies to show ads. We will update this page before or when ads are added, and explain how you can control them.</p>

<h2>Children</h2>
<p>Many Dunong users are children and their parents or teachers. We don't knowingly collect personal information from children on dunong.org. We encourage parents and teachers to guide children while they use the internet.</p>

<h2>Changes</h2>
<p>When we change this policy, we will update the date above.</p>

<h2>Contact</h2>
<p>Questions about privacy? Message us on the <a href="https://www.facebook.com/profile.php?id=61597358663423" rel="noopener">Dunong Facebook page</a>.</p>
</article></div></main>
''' + foot("en")
write("/en/privacy/", priv_en)
