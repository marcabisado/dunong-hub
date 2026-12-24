#!/usr/bin/env python3
"""Add exported Claude Duet / Motion files to the Kit.

Two kinds of posts take exports: prebuilt posts (Duet films; nothing posts
until the export arrives) and Kit posts with a "film" (a Motion upgrade of an
automatic reel; the automatic reel posts if the export is late).
A post with "ai_slot" is the ordinary backup for an AI video: when the video
arrives it takes the post over, with its AI captions, and Facebook auto-posting
is turned off for it so the owner can post it by hand with the AI label on.

Usage: python3 scripts/kit/ingest_exports.py <folder with downloaded files>

Each file is matched to a prebuilt post by its export name ("save" in the
week spec or kit/booked.json). Small differences are forgiven: case, a
" (1)" copy suffix, spaces/dashes, and a different image extension.
Videos become kit/media/<week>/<id>.mp4, images <id>.jpg, each with a
<id>-poster.jpg, and the post gets a new "v" so the Kit and auto-post
pick it up. Prints one line per file: ADDED, ALREADY, SKIPPED or UNKNOWN.
A post that already has its file is left alone unless --replace is given.
"""
import json, os, re, subprocess, sys, time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "kit"


def norm(name):
    stem, ext = os.path.splitext(name.lower())
    while os.path.splitext(stem)[1] in (".mp4", ".mov", ".png", ".jpg", ".jpeg", ".webm"):
        stem = os.path.splitext(stem)[0]          # "name.mp4.mp4"
    stem = re.sub(r"\s*\(\d+\)$", "", stem)          # "name (1)"
    stem = re.sub(r"[\s\-]+", "_", stem)
    return stem, ext


def specs():
    out = []
    for w in json.load(open(KIT / "weeks/index.json")):
        f = KIT / "weeks" / f"{w['id']}.json"
        if f.exists():
            out.append((f, KIT / "media" / w["id"]))
    out.append((KIT / "booked.json", KIT / "media/booked"))
    return out


def poster_from_video(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(src),
                    "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", str(dst)], check=True)


def main(folder):
    files = [p for p in Path(folder).iterdir() if p.is_file()]
    loaded = {f: json.load(open(f)) for f, _ in specs()}
    media = dict(specs())
    index = {}
    for f, d in loaded.items():
        for p in d.get("posts", []):
            if p.get("save") and (p.get("prebuilt") or p.get("film") or p.get("ai_slot")):
                index[norm(p["save"])[0]] = (f, p)
    changed = set()
    for src in sorted(files):
        stem, ext = norm(src.name)
        hit = index.get(stem)
        if not hit:
            print(f"UNKNOWN {src.name}")
            continue
        f, p = hit
        done = p.get("film_in") if not p.get("prebuilt") else p.get("v")
        if done and "--replace" not in sys.argv:
            print(f"ALREADY {src.name}: {p['id']} is already in the Kit (use --replace to swap it)")
            continue
        if p.get("ai_slot") and not p.get("ai"):
            if ext not in (".mp4", ".mov", ".webm", ".m4v"):
                print(f"SKIPPED {src.name}: {p['id']} needs a video"); continue
            if not p.get("ai_captions"):
                print(f"SKIPPED {src.name}: {p['id']} has no AI captions yet"); continue
            p["captions"] = p.pop("ai_captions")
            p["title"] = p.pop("ai_title", p.get("title", ""))
            p.update(kind="reel", ai=True, prebuilt=True, source="ai-video", autopost=False,
                     platforms=["fb", "ig", "tt", "yt"])
        out_dir = media[f]
        out_dir.mkdir(parents=True, exist_ok=True)
        if p["kind"] == "reel":
            if ext not in (".mp4", ".mov", ".webm", ".m4v"):
                print(f"SKIPPED {src.name}: {p['id']} needs a video"); continue
            dst = out_dir / f"{p['id']}.mp4"
            if ext == ".mp4":
                dst.write_bytes(src.read_bytes())
            else:
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:v", "libx264",
                                "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                                "-movflags", "+faststart", str(dst)], check=True)
            poster_from_video(dst, out_dir / f"{p['id']}-poster.jpg")
        else:
            try:
                im = Image.open(src).convert("RGB")
            except Exception:
                print(f"SKIPPED {src.name}: {p['id']} needs an image"); continue
            dst = out_dir / f"{p['id']}.jpg"
            im.save(dst, quality=92)
            th = im.copy(); th.thumbnail((540, 960)); th.save(out_dir / f"{p['id']}-poster.jpg", quality=85)
        p["v"] = int(time.time())
        if not p.get("prebuilt"):
            p["film_in"] = True   # keeps build.py from overwriting it
        changed.add(f)
        print(f"ADDED {src.name} -> {dst.relative_to(ROOT)} ({p['date']} {p['time']})")
    for f in changed:
        json.dump(loaded[f], open(f, "w"), ensure_ascii=False, indent=1)
        open(f, "a").write("\n")


if __name__ == "__main__":
    main(sys.argv[1])
