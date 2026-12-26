# Dunong Posting Kit (dunong.org/kit/)

Private page (noindex, not linked) with every reel and image for the week, plus titles and captions per platform.

- `kit/weeks/index.json`: list of weeks, newest first: `{id, label, start, end}`.
- `kit/weeks/<id>.json`: the week spec. Each post: `id, kind (reel|image), date, time, strand, title, slides|layout, captions {fb, ig, tt, yt}, story?, voice?`.
- `kit/src/`: real screenshots of the Dunong sites (webp) and the official logo. Re-capture when a site changes.
- `kit/media/<id>/`: rendered files (`rNN.mp4`, `iNN.jpg`, and `-poster.jpg` previews). Keep only the latest 8 weeks of media so the site stays small; older weeks stay in the index with their captions only if their media is kept, so remove them from `index.json` when pruning.

Build a week (needs ffmpeg, Pillow, numpy, opencv-python):

    python3 scripts/kit/build.py kit/weeks/<id>.json            # everything
    python3 scripts/kit/build.py kit/weeks/<id>.json r03 i02    # some posts

Slide types for reels: `hook` (pill, head, sub), `screen` (img; phone shots scroll with `scroll:[a,b]`, desktop shots zoom with `focus:[x,y]`, `zoom`), `art` (cover art + head), `list` (head + items shown one by one), `end` (head, url, line). Image layout: pill, head, sub, items, img, crop:[x0,y0,x1,y1], url.

Strands: agapay, laro, basa, bantay, presyo, dunong (hub). Dunong Asenso is not in the kit yet.

Backgrounds: `kit/src/bg/<key>-v.jpg` (9:16, reels) and `<key>-p.jpg` (4:5, images), made in Gemini; a post uses `bg` if set, else its strand; missing files fall back to the gradient.

Music: `scripts/kit/music.mp3` (the same track the Balitang Panalo reels use).

## Keeping the look fresh

- `kit/calendar.json` sets, by date: the font theme (`classic` Outfit+Inter, `modern` Poppins, `editorial` DM Serif Display + Plus Jakarta Sans, `warm` Fraunces + Nunito for holidays), the quarterly background set (`set` suffix such as `-s2`: the builder uses `<key>-s2-v.jpg` when it exists, else `<key>-v.jpg`), and the holiday `season`.
- During a season, posts with `"seasonal": true` use the season's background, and every reel's closing slide uses it too (else `end`).
- A post can override with `"bg"` or `"fonts"`; a week spec can set `"fonts"` for the whole week.
- `scripts/kit/prompts.py` writes `kit/bg-prompts.json`; `kit/backgrounds.html` lists every Gemini prompt with a copy button and whether its files exist.

## Gabay pillar (guide carousels)

- `kit/gabay-library.json` lists every Tagalog/Taglish guide on all Dunong sites by topic (built by `python3 scripts/kit/gabay.py <folder with the site clones>`), with the dates each was posted. Pick guides not posted in the last 8 weeks, rotating topics.
- A carousel post: `"kind": "carousel"`, `"pillar": "Gabay"`, `"topic"`, and `"cards"`: `cover` (pill, head, sub, img?), `point` (num or label, head, body list; "- " for bullets; big; note), `end` (head, url, line). 5 to 8 cards. Output: `<id>-1.jpg` … and `<id>.zip`.
- Captions for carousels: fb, ig and tt (TikTok photo mode); no YouTube.
- Facts only from the guide page itself (with its sources); never add numbers or dates the page doesn't state.

## Balitang Panalo pillar

From Dec 28, 2026: one post a week, the Thursday 6:00 PM carousel, promotes the Balitang Panalo WEBSITE itself (balita.dunong.org) or one of its benefit guides: its features and how each helps people. Never a single news story (owner's decision, Dec 18). One feature per slide, each with its real screen.

- Features to rotate: daily good news with "Paano i-claim"; weekly Top 10; Kalendaryo (holidays, long weekends, payouts, deadlines; add to phone calendar, .ics); Gabay benefit guides (gabay/: SSS and GSIS pension, 4Ps, AICS, PhilHealth, scholarships, TUPAD, holidays); board exam results and list of passers (board-exam-results/); topic and place pages (kategorya/, lugar/); search and Saved.
- Screenshots: serve a clone of marcabisado/balitang-panalo locally (`python3 -m http.server`) and capture with Playwright at 430x932, scale 2, routing fonts.googleapis.com to the woff files in scripts/kit/fonts and https://dunong.org/ assets to the dunong-hub clone (the shell can't reach those hosts). Save as kit/src/bp-<page>.webp. Point cards in a carousel take `"img"` and `"crop"` (crop a band about 0.4 of the page tall so it fills the card).
- `"strand": "balita"`, `"bg": "bp-<key>"`, audience Every Filipino, every caption ends with https://balita.dunong.org and "Libre, walang sign-up, para sa Pilipino."

## Fun style (Gen Z look)

- Playful posts (Pagbati, games, raffle, youth, kids, parties) use `"style": "fun"` with `"palette"`: pink, grape, sunset or mint. Bright gradient, big Bricolage Grotesque headlines (DM Sans body), tilted sticker labels, polaroid cards that pop in.
- Mark 1 to 3 key words per headline with asterisks to put them on a yellow marker: `"Pinoy Henyo, pero *Bible edition!*"`. Keep punctuation inside the asterisks.
- Keep the photo-background style for serious or practical posts (scams, money, church admin, weddings, wakes, guides). Fonts there: Bricolage Grotesque + DM Sans (warm), Outfit + Inter (classic), DM Serif Display + Plus Jakarta Sans (editorial, for solemn topics). Never mix a serif headline with a rounded body font.

## Bible Challenge (daily question and answer)

- Every day: a question post at 4:00 PM and its answer at 8:30 PM ("pillar": "Bible Challenge", Laro, audience Church, fun style).
- Take questions word for word from the game banks in marcabisado/dunong-laro: climb/play/bank.js (4 choices), quizbee/play/bank.js, sinoako/play/bank.js (5 clues: make it a reel, one clue per slide), henyo/play/bank.js. Use the Tagalog text and the reference; book names in Tagalog (Lucas, Mateo, Hukom...). Never repeat a question used in the last 12 weeks (search older week files).
- Both posts are VIDEOS (reels), never still images (owner's decision, Dec 18). 4 PM reel: a hook slide, then a `"t": "quiz"` slide (pill, head with *marker* words, choices, answer index, `"timer": true`, cta "Comment: A, B, C o D?"), then an end slide that says the answer comes at 8:30 PM and invites people to play the Bible group games (laro.dunong.org). 8:30 PM reel: a `"t": "quiz"` slide with `"reveal": true`, `"reveal_at"`, `"qpill": "TANONG KANINA, 4 PM"`, `"ref"` (question first, then the right answer turns green), then an end slide inviting them to play that game and visit the site. Model: q01/q02 in kit/weeks/2026-12-17.json. When the owner can export, make the pair as animations (Motion) instead (see Claude Duet section). Older image layouts (survey boards, clues with "big") may be used as a quiz slide inside a reel.
- The 4:00 PM post NEVER shows or hints the answer (not in the image, caption or story). The 8:30 PM post repeats the full question (all choices, clues or the empty board) and then reveals the answer.
- Rotate ALL the games through the week: Mon Bible Climb (A–D), Tue Bible Quiz Bee (true/false or identification), Wed Bible Bakbakan (empty board of N answers at 4 PM; full board with points at 8:30 PM via `"survey": [[answer, points], ...]`; say the points are Bible Bakbakan sample answers, never "survey of people"), Thu Bible Henyo (4 PM: `"clues"` written as Oo/Hindi/Pwede questions about the word, all true for it, plus `"big": "?"`; 8:30 PM: same clues and `"big": "<word>"`), Fri Bible Sino Ako? (clue reel at 4 PM; answer image with `"clues"` and `"big"` at 8:30 PM), Sat Bible Climb (harder), Sun Quiz Bee or a seasonal pick. Shepherd Squad gets a weekly "beat my score" Story instead.
- Captions ask people to comment their answer (never to tag or share), and say when the answer comes out; the answer caption says when the next challenge is.

## Claude Duet posts and pre-booked slots

The first week (Dec 16–22) was made in Claude Duet: 14 animated films (Motion) and 7 image posts, posted at 12 NN (video), 6 PM (image) and 8 PM (video), with an 8 AM Story idea. Those posts keep their slots; the Kit fills the other slots around them.

- A post with `"prebuilt": true` and `"source": "duet"` is never rendered by build.py. Its `film` is the Duet link and `save` the file name to export as. Until the file arrives, the Kit card says "Waiting for your export" and Facebook auto-posting skips it (the reminders ask for a manual post).
- Exports go in ONE place: the owner's Google Drive folder **Dunong Exports** (https://drive.google.com/drive/folders/1mVzgyalqMbdRfgFJHieOJEwsweSlK2Dm, shared "anyone with the link can view"), named with the post's `save` name. The page `kit/exports.html` lists every export still to do, in posting order, with Open and Copy name buttons. A scheduled task checks the folder every 2 hours (9:47 AM to 9:47 PM Manila), writes the new files' Drive ids and names to `kit/import-queue.json` and pushes; the workflow `.github/workflows/kit-import.yml` downloads them (any size; the Drive connector can't download over 10 MB), runs `python3 scripts/kit/ingest_exports.py <folder>` (forgives case, spaces, " (1)", doubled extensions like `.mp4.mp4`, PNG vs JPG), saves `kit/media/<week>/<id>.mp4|.jpg` plus `<id>-poster.jpg`, sets `"v"`, logs to `kit/import-log.json` and commits. Files stay in Drive (the connector can't move them); the log is how imports are remembered. A file sent in the chat is handled the same way.
- `kit/booked.json` holds posts for a future week that must run as they are (`posts`, media in `kit/media/booked/`) and finished Kit posts moved out of a busy week (`carry`). The Sunday build puts every booked post into its week unchanged (copying its media), builds around those slots, gives the carry posts new dates, then empties what it used.
- Video standard: the 12 NN and 8 PM videos and the Bible Challenge pairs are made as animations (Motion, like the Duet films) when the owner can export them; the automatic reels from build.py are the fallback, so a day never goes empty. When Claude makes a Motion film for a Kit post, add `"film"` (its claude.ai link) and `"save"` (`YYYY-MM-DD_HHMM_<ID>.mp4`) to that post. It then shows on the Exports to do page as an upgrade; the owner exports it into the same Drive folder, the import swaps it in and sets `"film_in": true` (build.py then never re-renders it). If the export is late, the automatic reel posts instead.

## Dunong first (masthead on everything)

Owner's rule (Dec 22, 2026): people must recognize **Dunong** before the product, guide or tool. build.py puts the same white masthead (Dunong logo + "Dunong" wordmark in the fixed brand font + the strand after a divider, e.g. "Dunong | Laro") on top of every reel frame from the first frame (except the end card, which has the big logo), every image and every carousel slide (except the end card). Reel content starts below `CONTENT_TOP` (300 px) so nothing collides with it. Don't remove it or move it per post. Motion films made for the Kit (and any future Duet-style film) must open with the same lockup in the first second and keep the Dunong name visible on top, then name the product; captions and titles start with the Dunong name too where it fits (e.g. "Dunong Laro: …").

Captions carry the name too: `brand_captions()` in build.py adds "Mula sa Dunong 🪔 dunong.org" (without the link on TikTok) to any platform caption that doesn't say Dunong. The Balitang Panalo kit (marcabisado/balitang-panalo) follows the same rule with the same masthead ("Dunong | Balitang Panalo", `wordmark()` in its scripts/style.py) and "Bahagi ng Dunong" in every caption. Keep the two mastheads looking alike: a change to one is made to the other.

## Weekly schedule (from Dec 28, 2026)

28 posts a week, 4 a day: 12:00 NN Awitan · 4:00 PM Bible Challenge question reel · 6:00 PM "Alam mo ba?" · 8:30 PM Bible Challenge answer reel. 21 reels, 5 images, 2 carousels. This replaces every older slot named in this file (9 AM, 10 AM, 3 PM, 8 PM, 9 PM).

| Day | 12:00 NN Awitan | 6:00 PM topic and format |
|---|---|---|
| Mon | reel | Money (Asenso), reel |
| Tue | image | Prices (Presyo), image |
| Wed | reel | Church life (other Agapay tools), reel |
| Thu | reel | Benefits or the Balitang Panalo website, carousel |
| Fri | image | Scams (Bantay), reel |
| Sat | image | Reading (Basa), image |
| Sun | reel | Weddings and wakes (Agapay, Damayan), carousel (Jan 3: the Commute Mo AI video at 7:00 PM instead) |

## AI videos (from Jan 3, 2027)

One or two of the week's 28 posts are AI videos: a short AI scene, real app screens, the Dunong voice, captions and music. The plan, scripts, dates, voice guide, budget and test rules are in the Masterplan section "AI video: one or two a week from Jan 3" (https://claude.ai/artifact/RTrUZEWnqab4oGg9atV7V8). They replace a post and never add one.

- **Slots:** Jan 3, 7:00 PM Commute Mo (replaces that day's 6:00 PM post) · Jan 8, 6:00 PM Bantay · Jan 13 and 20, 12:00 NN Awitan · Jan 18 and 25, 4:00 PM Bible Challenge · Jan 26, 6:00 PM Commute Mo (replaces the image).
- **Backup:** build the ordinary post for each of these slots too, unless the finished AI video is already in `kit/booked.json`. Give the backup `"ai_slot": "AI02"` (the video's number), `"save": "YYYY-MM-DD_HHMM_AI02.mp4"`, `"ai_title"`, `"ai_captions"` (fb, ig, tt, yt, each with the AI line) and `"note"`. When the owner puts the finished video in Dunong Exports, `ingest_exports.py` swaps it in, uses the AI captions and turns off Facebook auto-posting for it. If it never arrives, the ordinary post goes out as usual.
- **Numbers:** AI01 Jan 3 · AI02 Jan 8 · AI03 Jan 13 · AI04 Jan 18 · AI05 Jan 20 · AI06 Jan 25 · AI07 Jan 26.
- **Fields:** `"ai": true`, `"prebuilt": true`, `"source": "ai-video"`, `"autopost": false`, `"platforms": ["fb","ig","tt","yt"]`, `"save": "YYYY-MM-DD_HHMM_AI##.mp4"`, and `"note"` for what to recheck. Keep all of them when a booked post moves into its week.
- **Posting is by hand on every platform, Facebook too**, because `autopost.py` doesn't send Facebook's AI label (`is_ai_generated`) yet. When it does and a test post shows the label, drop `"autopost": false`.
- **Labels:** "AI-generated scene" on the opening scene, "AI-generated ang boses at background scenes. Totoong screen ng app ang ipinakita." on the end card and in every caption, and the platform's own AI label.
- **Voice:** the ElevenLabs clone "Dunong Oss" (owner has permission). No own-voice recording is asked for; it is only the backup. Don't use the AI voice on Asenso, health or benefits posts, and never let it claim a personal experience.
- **Facts:** recheck fares, prices and steps the day before or the day of posting.

## Hooks, endings and series (from Dec 28, 2026)

- The first words on screen are the viewer's problem, as a question they say yes to ("Worship leader ka ba na walang chords tuwing Linggo?", "Magkano talaga ang pamasahe mo?"). The Dunong masthead is on every frame, but no logo, title or "BAGO" slide comes before the hook.
- The opening makes a promise that only the last screen pays off. One idea and at most 5 screens; aim for 15 to 22 seconds.
- Give people something to send or save: dates, amounts, lists, steps. No "i-share kay Nanay", "i-tag" or "comment YES".
- Name the series and its next post in the end card or caption: "Bible Challenge araw-araw, 4 PM", "Presyo tuwing Martes, 6 PM".
- One destination per post: a guide page, an app to install, the pastors' group or the email list.

## Bible Challenge test (Dec 28, 2026 to Jan 10, 2027)

- Mon, Wed, Fri, Sun: question at 4:00 PM, answer at 8:30 PM (as in the Bible Challenge section).
- Tue, Thu, Sat: each reel is complete by itself. The 4:00 PM reel is one `"t": "quiz"` slide with `"reveal": true, "timer": true, "reveal_at": 6` (time to read, a countdown bar, then the answer with its reference), then the end slide. The 8:30 PM reel is a HARDER question from the same game, built the same way. Its caption says so, and neither caption gives the answer away.
- Give these posts `"test": "split"` or `"test": "reveal"` so they can be compared on Jan 10 by average % watched and comments per 1,000 views.

## Awitan every day (from Dec 28, 2026)

Awitan (agapay.dunong.org/songs) is the most-used Dunong app, so every week has at least 7 Awitan posts, one a day at 12:00 NN: a mix of reels, images and at most 1 carousel. Follow the "Awitan" section of the Masterplan for the weekly themes and hooks.

- Open on a real moment in a worship team's week ("Anong key ulit?"), not on the app's name, a role name or a number of steps. The Dunong masthead stays on top.
- Show one screen, large and readable, doing one thing. Claims come only from the Awitan guides on agapay.dunong.org/guides/.
- Ask for one action: "I-send sa worship leader ninyo." Then the link agapay.dunong.org/songs.
- Never show copyrighted lyrics on screen: use public domain songs from the Awitan Library.
- A real church, its people or its words appear only with their permission.

## Image post look (sleek, Dec 26)

Owner's rules: image posts must not look like a document, must feel sleek enough for Gen Z, with a centered, smaller headline and plenty of negative space so the image breathes. `render_image` (photo style) is a poster with wide margins (96 px): small Dunong masthead, a small spaced tag (from `pill`), a centered headline in Plus Jakarta Sans ExtraBold (66 px, at most 3 lines) with the audience opener (text up to the first comma) or `*marked*` words on an accent bar, then EITHER
- no points: a centered `sub` (max 2 lines), a centered CTA pill with the URL, and the real screenshot in a phone mockup (browser card for wide crops) centered below, bleeding off the bottom; text-only posts are centered vertically;
- points: up to 3 `items` on the left as plain lines with a numbered dot (no boxes), the CTA pill under them, and a tilted phone on the right. `sub` is not shown.
Write for it: headline 6 to 12 words, sub one short sentence, at most 3 items under about 60 characters each, and a `crop` that starts at the most interesting part of the screen. Points that don't fit are dropped, never cut. Fun-style and quiz images are unchanged.

## Which platforms get which post

Facebook gets every post (auto-posted). TikTok and YouTube Shorts get the videos only, except the 8:30 PM Bible Challenge reel, which is for Facebook only from Dec 28, 2026. Instagram gets only the AI videos from Dec 28, 2026 to Jan 31, 2027 (it starts from 0 followers), always by hand. A week is 28 posts on Facebook, 14 reels each on TikTok and YouTube Shorts (15 in the weeks of Jan 3 and Jan 26), and 0 to 2 on Instagram: about 30 uploads by hand, 4 or 5 a day. No Instagram captions are needed for other posts in this period.

Because TikTok and YouTube have no 8:30 PM reel: on split days (Mon, Wed, Fri, Sun) their 4:00 PM captions say "Sagot: sa comments mamayang 8:30 PM", the 4:00 PM end slide says only that the answer comes at 8:30 PM (never "next video"), and the 4:00 PM post gets an `"answer_comment"` field: the short comment to paste there at 8:30 PM (the answer with its Bible reference, then laro.dunong.org). Don't write TikTok or YouTube captions for the 8:30 PM post. build.py sets each post's `"platforms"` (fb, ig, tt, yt) by this rule unless the post already has one; the Kit page and the reminders show it. Stories (8 AM) go on Facebook only until Jan 31, 2027.
