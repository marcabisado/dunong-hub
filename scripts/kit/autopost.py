#!/usr/bin/env python3
"""Auto-post the Dunong posting Kit to the Dunong Facebook Page (Facebook only; Instagram, TikTok
and YouTube stay manual).

Runs from GitHub Actions (.github/workflows/kit-autopost.yml) 8 AM to 11 PM Manila. GitHub starts
the job late and only about once an hour, so each run stays on while a post is coming up (--next-wait)
and posts at its exact time.
For every post in the current week (kit/weeks/index.json -> kit/weeks/<id>.json) dated today whose time
has come and is not more than `grace_hours` late, it publishes with the post's Facebook caption
(captions.fb.text):
  - reel      -> a Facebook Reel (kit/media/<week>/<id>.mp4)
  - image     -> a photo post (kit/media/<week>/<id>.jpg)
  - carousel  -> one multi-photo post with every slide (<id>-1.jpg ... <id>-N.jpg)
What was posted is recorded in kit/autopost-log.json (the Kit page shows it), so nothing is posted twice.
A failed post is retried on later runs, up to `max_tries` times.

Settings: kit/autopost.json. The Meta token is the GitHub secret META_TOKEN: a non-expiring System
User token (or a Page token) with pages_show_list, pages_read_engagement and pages_manage_posts for
the Dunong Page. The same System User token used for Balitang Panalo works once the Dunong Page is
assigned to that System User.

  python3 scripts/kit/autopost.py            # post what is due (needs "enabled": true)
  python3 scripts/kit/autopost.py --check    # check the token and Page; posts nothing
  python3 scripts/kit/autopost.py --dry-run  # show what would be posted now; posts nothing
  python3 scripts/kit/autopost.py --next-wait 120  # seconds until the next post in 120 minutes (empty = none)
Standard library only.
"""
import argparse, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANILA = datetime.timezone(datetime.timedelta(hours=8))
CFG_PATH = os.path.join(ROOT, "kit", "autopost.json")
LOG_PATH = os.path.join(ROOT, "kit", "autopost-log.json")
DEFAULTS = {"enabled": False, "start_date": "", "page_id": "", "site": "https://dunong.org",
            "graph_version": "v23.0", "grace_hours": 4, "max_posts_per_run": 3, "max_tries": 3, "keep_days": 21}


def now_manila():
    return datetime.datetime.now(MANILA)


def parse_time(label):
    s = str(label or "").strip().lower()
    if re.match(r"^12(:00)?\s*(nn|noon)", s):
        return 720
    m = re.match(r"^(\d{1,2})(?::(\d{2}))?\s*(am|pm)", s)
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if ap == "pm" and h != 12: h += 12
    if ap == "am" and h == 12: h = 0
    return h * 60 + mi


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1); f.write("\n")


class GraphError(Exception):
    pass


class Graph:
    def __init__(self, token, version):
        self.token, self.version, self.base = token, version, f"https://graph.facebook.com/{version}"

    def call(self, method, path, params=None, token=None):
        params = dict(params or {}); params["access_token"] = token or self.token
        url = self.base + "/" + path.lstrip("/"); data = None
        if method == "GET":
            url += "?" + urllib.parse.urlencode(params)
        else:
            data = urllib.parse.urlencode(params).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=120) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                err = json.loads(body).get("error", {}); msg = f"{err.get('type', 'Error')} {err.get('code', '')}: {err.get('message', body)}"
            except Exception:
                msg = body[:300]
            raise GraphError(f"HTTP {e.code} on {path}: {msg}") from None


def resolve(graph, cfg):
    """(page_id, page_name, page_token)"""
    me = graph.call("GET", "me", {"fields": "id,name"})
    page_id = str(cfg.get("page_id") or "")
    if page_id and me.get("id") == page_id:
        return page_id, me.get("name", ""), graph.token
    if not page_id:
        accts = graph.call("GET", "me/accounts", {"fields": "id,name"}).get("data", [])
        names = ", ".join(f"{a['name']} = {a['id']}" for a in accts) or "none"
        raise GraphError(f"Set page_id in kit/autopost.json. Pages this token can see: {names}")
    try:
        page = graph.call("GET", page_id, {"fields": "id,name,access_token"})
    except GraphError as e:
        try:
            accts = graph.call("GET", "me/accounts", {"fields": "id,name"}).get("data", [])
        except GraphError:
            accts = []
        names = ", ".join(f"{a['name']} = {a['id']}" for a in accts) or "none"
        raise GraphError(f"Can't open Page {page_id} ({e}). Pages this token can see: {names}") from None
    if not page.get("access_token"):
        raise GraphError("No Page token: assign the Dunong Page to the System User (Full control) with the pages_* permissions.")
    return page_id, page.get("name", ""), page["access_token"]


def fb_photo(graph, page_id, tok, url, caption=None, published=True):
    p = {"url": url, "published": "true" if published else "false"}
    if caption: p["message"] = caption
    r = graph.call("POST", f"{page_id}/photos", p, token=tok)
    if not r.get("id"): raise GraphError(f"No photo id returned: {r}")
    return r.get("post_id") or r["id"], r["id"]


def fb_album_post(graph, page_id, tok, urls, caption):
    ids = []
    for u in urls:
        _, pid = fb_photo(graph, page_id, tok, u, published=False); ids.append(pid)
    params = {"message": caption}
    for i, pid in enumerate(ids):
        params[f"attached_media[{i}]"] = json.dumps({"media_fbid": pid})
    r = graph.call("POST", f"{page_id}/feed", params, token=tok)
    if not r.get("id"): raise GraphError(f"Multi-photo post failed: {r}")
    return r["id"]


def fb_reel(graph, page_id, tok, url, caption):
    start = graph.call("POST", f"{page_id}/video_reels", {"upload_phase": "start"}, token=tok)
    vid = start.get("video_id")
    if not vid: raise GraphError(f"Reel upload didn't start: {start}")
    req = urllib.request.Request(f"https://rupload.facebook.com/video-upload/{graph.version}/{vid}", data=b"", method="POST",
                                 headers={"Authorization": f"OAuth {tok}", "file_url": url})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            up = json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise GraphError(f"Reel upload failed: HTTP {e.code} {e.read().decode(errors='replace')[:300]}") from None
    if not up.get("success", True): raise GraphError(f"Reel upload failed: {up}")
    fin = graph.call("POST", f"{page_id}/video_reels", {"upload_phase": "finish", "video_id": vid,
                     "video_state": "PUBLISHED", "description": caption}, token=tok)
    if not fin.get("success"): raise GraphError(f"Reel publish failed: {fin}")
    for _ in range(30):
        # Facebook has already accepted the reel here. If only this look-up fails, the post still counts as
        # done: treating it as failed would post the reel a second time.
        try:
            st = graph.call("GET", vid, {"fields": "status"}, token=tok).get("status") or {}
        except (GraphError, urllib.error.URLError, TimeoutError) as e:
            print(f"status look-up failed, trying again: {e}"); time.sleep(10); continue
        if st.get("video_status") == "error" or (st.get("processing_phase") or {}).get("status") == "error":
            raise GraphError(f"Facebook couldn't process the reel: {json.dumps(st)[:300]}")
        if (st.get("publishing_phase") or {}).get("status") == "complete" or st.get("video_status") == "ready":
            break
        time.sleep(10)
    return vid


def current_posts(now):
    today = now.strftime("%Y-%m-%d"); out = []
    for w in load(os.path.join(ROOT, "kit", "weeks", "index.json"), []):
        if w.get("start", "") <= today <= w.get("end", ""):
            spec = load(os.path.join(ROOT, "kit", "weeks", w["id"] + ".json"), {"posts": []})
            out += [(spec["id"], p) for p in spec.get("posts", []) if p.get("date") == today]
    return out


def media_urls(cfg, week, p):
    base = f"{cfg['site'].rstrip('/')}/kit/media/{week}/{p['id']}"; v = f"?v={p.get('v', '')}"
    if p["kind"] == "reel": return [base + ".mp4" + v]
    if p["kind"] == "image": return [base + ".jpg" + v]
    if p["kind"] == "carousel": return [f"{base}-{i + 1}.jpg{v}" for i in range(len(p.get("cards", [])))]
    return []


def files_exist(week, p):
    d = os.path.join(ROOT, "kit", "media", week)
    if p["kind"] == "reel": return os.path.exists(os.path.join(d, p["id"] + ".mp4"))
    if p["kind"] == "image": return os.path.exists(os.path.join(d, p["id"] + ".jpg"))
    return all(os.path.exists(os.path.join(d, f"{p['id']}-{i + 1}.jpg")) for i in range(len(p.get("cards", []))))


def due(cfg, log, now):
    mins = now.hour * 60 + now.minute; grace = int(float(cfg["grace_hours"]) * 60); out = []
    if now.strftime("%Y-%m-%d") < str(cfg.get("start_date") or ""): return out
    for week, p in current_posts(now):
        cap = ((p.get("captions") or {}).get("fb") or {}).get("text")
        t = parse_time(p.get("time"))
        if not cap or t is None or t > mins or mins - t > grace or p.get("autopost") is False: continue
        if p.get("prebuilt") and not files_exist(week, p): continue   # export not sent yet: the reminder asks for a manual post
        key = f"{week}|{p['id']}"; e = log["posts"].get(key, {})
        if e.get("id") or e.get("tries", 0) >= int(cfg["max_tries"]): continue
        out.append((t, week, p, key))
    return sorted(out, key=lambda x: x[0])


def next_wait(cfg, log, now, window):
    """Seconds until the job should look again, or None when nothing is coming within `window` minutes."""
    if not cfg["enabled"] or now.strftime("%Y-%m-%d") < str(cfg.get("start_date") or ""): return None
    if due(cfg, log, now): return 300   # a failed post waits 5 minutes before its next try
    secs = now.hour * 3600 + now.minute * 60 + now.second; waits = []
    for week, p in current_posts(now):
        t = parse_time(p.get("time")); e = log["posts"].get(f"{week}|{p['id']}", {})
        if t is None or p.get("autopost") is False or e.get("id") or e.get("tries", 0) >= int(cfg["max_tries"]): continue
        if not ((p.get("captions") or {}).get("fb") or {}).get("text"): continue
        if 0 < t * 60 - secs <= window * 60: waits.append(t * 60 - secs + 3)
    return min(waits) if waits else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--next-wait", type=int, metavar="MINUTES")
    a = ap.parse_args()
    cfg = dict(DEFAULTS, **load(CFG_PATH, {})); log = load(LOG_PATH, {"updated": "", "posts": {}}); log.setdefault("posts", {})
    now = now_manila()
    if a.next_wait:
        w = next_wait(cfg, log, now, a.next_wait); print("" if w is None else w); return 0
    if a.dry_run:
        for t, week, p, key in due(cfg, log, now): print(f"DUE {p['time']}: {p['kind']} {p['id']} · {p.get('title', '')}")
        print("dry run: nothing posted"); return 0
    token = os.environ.get("META_TOKEN", "").strip()
    if not token:
        print("META_TOKEN is not set yet (repo Settings → Secrets and variables → Actions). Nothing posted.")
        return 1 if a.check else 0
    graph = Graph(token, cfg["graph_version"])
    if a.check:
        pid, name, page_tok = resolve(graph, cfg)
        print(f"OK Facebook Page: {name} ({pid})")
        for key, e in log["posts"].items():   # is each of today's posts really on the Page?
            if e.get("date") == now.strftime("%Y-%m-%d") and e.get("id"):
                try:
                    r = graph.call("GET", e["id"], {"fields": "permalink_url" if "_" in e["id"] else "permalink_url,published,status"}, token=page_tok)
                    print(f"{e['time']} {key}: {json.dumps(r)[:400]}")
                except GraphError as err: print(f"{e['time']} {key}: NOT FOUND {err}")
        vids = graph.call("GET", f"{pid}/video_reels", {"fields": "id,created_time,permalink_url,description", "limit": "6"}, token=page_tok).get("data", [])
        for v in vids: print("REEL", v.get("created_time"), v.get("id"), v.get("permalink_url"), (v.get("description") or "")[:50].replace("\n", " "))
        print("Due right now: " + (", ".join(f"{p['time']} {p.get('title', '')[:40]}" for _, _, p, _ in due(cfg, log, now)) or "none"))
        print("Auto-posting is " + ("ON" if cfg["enabled"] else "OFF (set \"enabled\": true in kit/autopost.json)"))
        return 0
    if not cfg["enabled"]:
        print("kit/autopost.json has \"enabled\": false; nothing posted."); return 0
    todo = due(cfg, log, now)
    if not todo:
        print("Nothing due."); return 0
    page_id, _, tok = resolve(graph, cfg); failures = []
    for t, week, p, key in todo[: int(cfg["max_posts_per_run"])]:
        e = log["posts"].setdefault(key, {"title": p.get("title", ""), "date": p["date"], "time": p["time"]})
        cap = p["captions"]["fb"]["text"].strip()
        if not files_exist(week, p):
            e.update(error="media file missing", tries=int(cfg["max_tries"])); print(f"SKIP {p['time']} {p['id']}: file missing"); continue
        urls = media_urls(cfg, week, p)
        try:
            if p["kind"] == "reel": pid = fb_reel(graph, page_id, tok, urls[0], cap)
            elif p["kind"] == "image": pid, _ = fb_photo(graph, page_id, tok, urls[0], cap)
            else: pid = fb_album_post(graph, page_id, tok, urls, cap)
            e.update(id=pid, at=now_manila().isoformat(timespec="seconds")); e.pop("error", None)
            print(f"POSTED {p['time']} {p['id']}: {p.get('title', '')}")
        except (GraphError, urllib.error.URLError, TimeoutError) as err:
            e["tries"] = e.get("tries", 0) + 1; e["error"] = str(err)[:400]
            if e["tries"] >= int(cfg["max_tries"]): failures.append(f"{p['time']} {p.get('title', '')[:50]}: {err}")
            print(f"FAILED {p['time']} {p['id']} (try {e['tries']}/{cfg['max_tries']}): {err}")
    cutoff = (now - datetime.timedelta(days=int(cfg["keep_days"]))).strftime("%Y-%m-%d")
    for k in [k for k, v in log["posts"].items() if v.get("date", "") < cutoff]: del log["posts"][k]
    log["updated"] = now_manila().isoformat(timespec="seconds"); save(LOG_PATH, log)
    if failures:
        print("GAVE UP after retries: " + " | ".join(failures)); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
