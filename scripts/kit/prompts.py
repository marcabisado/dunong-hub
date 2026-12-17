"""Write kit/bg-prompts.json: copy-paste Gemini prompts for every background the Kit can use.
Shown with copy buttons on dunong.org/kit/backgrounds.html. Run after changing scenes or kit/calendar.json:
    python3 scripts/kit/prompts.py
"""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def prompt(scene, base, accent, style="photorealistic, cinematic soft lighting, shallow depth of field", end=False, extra=""):
    if end:
        layout = ("The center is softly blurred and slightly darker so a logo and a web address can sit on it; "
                  "deep base color at the top and bottom.")
    else:
        layout = ("The scene fills the upper-right third and fades in along the bottom edge; the left side and the middle "
                  "stay deep, dark and calm, empty space for text and a phone screenshot.")
    return (f"Premium editorial background for a vertical social media video, 9:16 portrait aspect ratio (tall phone screen), "
            f"{style}. Scene: {scene}. {layout} Base color {base}. Two or three thin diagonal light streaks in {accent} run from "
            f"the top-right corner toward the center, with a very faint grid texture over the dark area. {extra}"
            f"No text, no letters, no logos, no brand names, no watermarks, no faces looking at the camera, no recognizable people.")

CROSS = "If a cross appears it is a plain wooden cross (no crucifix, no statues or religious images). "

# key: (what it is for, scene, base, accent, style or None, extra)
BASE = {
 "agapay": ("Church tools", "inside a simple Filipino church hall, wooden pews, a small stage with a TV screen on the wall, folding chairs, capiz-shell windows", "deep navy #0F1E3A", "warm gold #E3C786", None, CROSS),
 "agapay-worship": ("Worship Service Suite, Awitan, Pangaral, Tunog", "a Filipino church stage during worship practice seen from the back of the hall, keyboard, acoustic guitar, drum set, mic stands, a projector screen glowing soft white", "deep navy #0F1E3A", "warm gold #E3C786 with a touch of turquoise #40E0D0", None, CROSS),
 "agapay-wedding": ("Wedding guides, change-of-venue affidavit", "a garden wedding setup in the Philippines, white chairs in rows, an arch with white flowers and greenery, string lights, coconut trees", "deep navy #0F1E3A", "champagne gold #E3C786", None, ""),
 "agapay-office": ("Certificates, ID, Pagbati, Takda, documents", "a small church office desk, a laptop, a printer, a neat stack of certificates, a mug, a wall calendar, a desk lamp", "deep navy #0F1E3A", "warm gold #E3C786", None, CROSS),
 "laro": ("Group Bible games", "a Filipino church youth fellowship game night, a projector beam on a white wall, silhouettes of teens cheering seen from behind, colorful paper banderitas overhead", "deep blue #10233A", "bright green #8FCF6A and gold #E3C786", None, ""),
 "laro-kids": ("Shepherd Squad, kids' games", "a playful desert-and-hills landscape, sand dunes, palm trees, a winding path to a distant glowing city on a hill, a few sheep", "deep blue #10233A", "green #8FCF6A and gold #E3C786", "bright illustrated 3D game style, soft lighting", ""),
 "basa": ("Dunong Basa", "a child's reading corner in a Filipino home, a small wooden table, an open picture book, a tablet leaning on books, a capiz window, a potted plant", "deep teal #0E2A33", "turquoise #5FD3C6 and warm amber #F2B84B", None, ""),
 "bantay": ("Scam guides", "a smartphone lying on a table with its screen glowing a faint red warning, a blurred city street through a window", "deep plum #1F1A2E", "coral red #F07A5A and amber #F2C14E", "photorealistic, cinematic moody lighting, shallow depth of field", "No readable screen content. "),
 "presyo": ("Krudo, gas guides", "a Metro Manila gas station, fuel pumps under a lit canopy, a jeepney and a motorcycle passing with light trails, the city skyline behind", "deep navy-blue #0F2747", "sky blue #7FB2F0 and amber #F2B84B", None, ""),
 "asenso": ("Money, work and small-business guides (Dunong Asenso)", "a small Filipino sari-sari store counter in warm morning light, a notebook ledger, a calculator, coins and bills in a tin, jars of candies, a phone showing a simple chart", "deep green #0F2A1C", "fresh green #7BD389 and gold #F2C14E", None, "No readable screen content. "),
 "damayan": ("Wakes and bereavement guides (Dunong Damayan)", "a calm, dignified Filipino wake setting at evening, white flowers, soft candle glow, rows of monobloc chairs, a small table with a guest book; peaceful and hopeful", "deep warm brown-black #1E1A14", "soft gold #E3C786 and pale lilac #B9A7E6", None, "No casket close-up, no photos of people, not scary. "),
 "balita": ("Good news, benefits and government-service guides (Balitang Panalo)", "a bright Philippine town plaza in the morning, a municipal hall, people lining up calmly at a help desk under a tent, a jeepney passing, blue sky", "deep navy #0E1F3D", "bright gold #F2B705 and sky blue #5AA9FF", None, ""),
 "dunong": ("Hub and overview posts", "a Filipino town and rice fields seen from a hill, mist in the valley, a warm glow on the horizon like a lamp being lit", "deep navy #13294B", "golden amber #F2B84B and soft teal #5FD3C6", None, ""),
}
END = ("Closing slide of every reel", "a calm, warm sunrise sky over the Philippine sea, soft clouds, a gentle golden glow behind the center", "deep navy #13294B", "golden amber #F2B84B")

# quarterly refresh: same subjects, new time of day / weather / framing so the feed keeps changing
SETS = {
 "-s2": ("Summer look (Mar to May)", "bright summer morning light, clear blue sky, warm sunshine", "seen from a new angle, closer and lower than before"),
 "-s3": ("Rainy-season look (Jun to Aug)", "rainy season, soft overcast light, wet surfaces with gentle reflections, a cozy indoor glow", "wide shot from the opposite side of the room or street"),
 "-s4": ("Ber-months look (Sep to Nov)", "early evening golden hour, the first small Christmas lights and a simple parol appearing in the scene", "slightly high angle, looking down"),
 "-s5": ("Christmas-season look (Dec to Feb)", "night scene with warm Christmas lights and a glowing parol, soft bokeh", "medium shot with more depth"),
}

# seasonal backgrounds (for posts tied to the season and for every reel's closing slide during it)
SEASONS = {
 "pasko": ("a Filipino Christmas night outside a small church, a big glowing parol star, string lights on a mango tree, a simple belen in silhouette, warm bokeh", "deep navy #0F1E3A", "warm gold #E3C786 with a soft red glow", CROSS),
 "bagong-taon": ("New Year's Eve over a Filipino neighborhood, fireworks bursting above the rooftops, a basket of round fruits on a table in soft focus", "deep navy #13294B", "gold #F2B84B", ""),
 "puso": ("Hearts month in the Philippines, a simple table with a small bouquet, handwritten cards and warm fairy lights, soft pink and red bokeh", "deep navy #1A1F3A", "rose pink #F28BA8 and gold #F2B84B", ""),
 "graduation": ("a Philippine school covered court decorated for graduation and moving-up day, rows of chairs, a stage with a simple backdrop, toga caps on a table, balloons", "deep navy #13294B", "gold #F2B84B and sky blue #7FB2F0", ""),
 "semana-santa": ("a quiet hill at dawn in the Philippines with a single plain wooden cross in silhouette, soft mist, the first light of sunrise", "deep navy #101A33", "soft gold #E3C786 and pale violet #B9A7E6", "No crucifix, no statues, no people. "),
 "summer-vbs": ("a bright Filipino churchyard in summer set up for Vacation Bible School, a colorful tarp tent, small chairs, crayons and paper crafts on tables, palm trees", "deep blue #10233A", "sunny yellow #F2C14E and green #8FCF6A", ""),
 "balik-eskwela": ("a Filipino public school classroom on the first day of school, wooden desks, a green chalkboard, new notebooks and pencils, sunlight through louver windows", "deep teal #0E2A33", "turquoise #5FD3C6 and amber #F2B84B", ""),
 "kalayaan": ("a Philippine flag waving on a flagpole against a bright morning sky, a plaza with trees, confetti in the distance", "deep navy #0F2747", "gold #F2C14E, red #E2463F and blue #3B6FD6", ""),
 "wika": ("Buwan ng Wika in a Philippine school, a table with books in Filipino, a banig mat, capiz lamps and a small display of native crafts", "deep teal #0E2A33", "amber #F2B84B and coral #F07A5A", ""),
 "guro": ("a teacher's desk in a Philippine classroom after school, a stack of notebooks, a red pen, an apple and a small bouquet of flowers, a chalkboard behind", "deep teal #0E2A33", "warm amber #F2B84B and turquoise #5FD3C6", ""),
 "undas": ("candles glowing softly in the evening at a calm, well-kept Philippine memorial park, white flowers, peaceful and respectful mood", "deep navy #101A33", "soft gold #E3C786", "Peaceful and hopeful, not scary. "),
}

def main():
    cal = json.load(open(os.path.join(ROOT, "kit", "calendar.json"), encoding="utf-8"))
    when = {}
    for e in cal:
        if "season" in e: when.setdefault(e["season"], []).append(f'{e["from"]} to {e["to"]}')
        if "set" in e and e["set"]: when.setdefault("set" + e["set"], []).append(f'{e["from"]} to {e["to"]}')
    out = []
    for k, (use, sc, base, ac, st, ex) in BASE.items():
        out.append({"group": "Base set (in use now)", "key": k, "use": use, "prompt": prompt(sc, base, ac, st or "photorealistic, cinematic soft lighting, shallow depth of field", extra=ex)})
    out.append({"group": "Base set (in use now)", "key": "end", "use": END[0], "prompt": prompt(END[1], END[2], END[3], end=True)})
    for k, (sc, base, ac, ex) in SEASONS.items():
        out.append({"group": "Seasons and holidays", "key": k, "use": "Holiday posts, and every reel's closing slide during " + "; ".join(when.get(k, ["(not on the calendar)"])),
                    "when": when.get(k, []), "prompt": prompt(sc, base, ac, extra=ex)})
    for sfx, (label, mood, angle) in SETS.items():
        for k, (use, sc, base, ac, st, ex) in BASE.items():
            out.append({"group": f"{label} refresh", "key": k + sfx, "use": use, "when": when.get("set" + sfx, []),
                        "prompt": prompt(f"{sc}; {mood}; {angle}", base, ac, st or "photorealistic, cinematic soft lighting, shallow depth of field", extra=ex)})
        out.append({"group": f"{label} refresh", "key": "end" + sfx, "use": END[0], "when": when.get("set" + sfx, []),
                    "prompt": prompt(f"{END[1]}; {mood}", END[2], END[3], end=True)})
    json.dump(out, open(os.path.join(ROOT, "kit", "bg-prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "prompts")

if __name__ == "__main__":
    main()
