#!/usr/local/bin/python3
"""AIGodsStudio 3-channel YouTube pipeline.

  generate         make items into queue/pending_approval/<channel>/<item_id>/
  review           list items waiting for approval (or another state)
  approve          move pending_approval -> approved (by id, or --all --channel X)
  reject           move pending_approval -> rejected
  upload-approved  DRY RUN by default; uploads private + publishAt only with --yes
  doctor           check FFmpeg, fonts, raqm, edge-tts, FreeLLMAPI, OAuth files

Nothing is ever uploaded unless it is in queue/approved and you pass --yes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import secrets
import shutil
import subprocess
import sys
import traceback
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aigods import config, llm, queue  # noqa: E402

SHORT_CODE = {"channel_en_voiceover": "en", "channel_te_voiceover": "te", "channel_music_trending": "music"}


def _today_ist() -> date:
    return datetime.now(queue.IST).date()


def _recent_topics(channel: str, n=12) -> list[str]:
    ms = []
    for st in ("pending_approval", "approved", "uploaded"):
        for p in queue.items(st, channel):
            try:
                m = queue.read_manifest(p)
                ms.append((m.get("created_at", ""), m.get("topic", "")))
            except Exception:  # noqa: BLE001
                pass
    return [t for _, t in sorted(ms, reverse=True)[:n] if t]


def cmd_generate(a):
    from aigods import render  # heavy imports only when rendering
    config.ensure_layout()
    channels = config.CHANNEL_IDS if a.channel == "all" else [a.channel]
    day = date.fromisoformat(a.date) if a.date else _today_ist()
    failures, made = 0, []
    for cid in channels:
        ch = config.channel_config(cid)
        taken = queue.taken_slots(cid)
        plan = [("short", i + 1) for i in range(a.shorts)] + [("long", i + 1) for i in range(a.long)]
        print(f"\n== {cid}: {a.shorts} short(s), {a.long} long for {day} (IST) {'[DRY RUN]' if a.dry_run else ''}")
        for kind, n in plan:
            item_id = f"{day:%Y%m%d}-{SHORT_CODE.get(cid, cid)}-{kind}{n:02d}-{secrets.token_hex(2)}"
            seed = hashlib.sha256(f"{item_id}".encode()).hexdigest()
            print(f"\n-> {item_id}")
            content = llm.generate_content(ch, kind, seed, _recent_topics(cid), offline=a.offline)
            print(f"  [text] Source: {content['source']}  ({content.get('source_detail', '')})")
            print(f"  [text] {content['title']}")
            slot = queue.next_slot(ch, kind, day, taken)
            vcfg = config.pipeline_config()["video"]
            w, h = vcfg["short_size"] if kind == "short" else vcfg["long_size"]
            manifest = {
                "item_id": item_id, "channel_id": cid, "channel_name": ch.get("display_name"), "kind": kind,
                "format": f"{w}x{h}", "language": ch["language"],
                "title": content["title"], "description": content["description"], "tags": content["tags"],
                "topic": content.get("topic"), "script_lines": content.get("script_lines", []),
                "content_source": content["source"], "content_source_detail": content.get("source_detail", ""),
                "Source": content["source"],
                "scheduled_publish_ist": slot.isoformat(), "timezone": "Asia/Kolkata",
                "approval_status": "dry_run" if a.dry_run else "pending_approval",
                "created_at": datetime.now(queue.IST).isoformat(timespec="seconds"),
                "pipeline_host": platform.node(),
            }
            if a.dry_run:
                d = config.DRY_RUN / cid / item_id
                d.mkdir(parents=True, exist_ok=True)
                queue.write_manifest(d, manifest)
                print(f"  [dry-run] plan only, nothing rendered: {d}")
                made.append(d)
                continue
            build = config.QUEUE / ".building" / item_id
            build.mkdir(parents=True, exist_ok=True)
            try:
                renderer = render.render_music if ch["type"] == "music" else render.render_voiceover
                info = renderer(build, ch, content, kind, seed, max_seconds=a.max_seconds)
                manifest.update(info)
                queue.write_manifest(build, manifest)
                dest = config.PENDING / cid / item_id
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(build), str(dest))
                v = info["verify"]
                print(f"  [ok] {v['width']}x{v['height']} {info['duration_seconds']:.1f}s, {v['size_mb']} MB, "
                      f"tts={info.get('tts_source')}, music={info.get('music_source')}, "
                      f"encoder={info['encoder']} ({info['render_seconds']}s)")
                print(f"  [queued] {dest}")
                made.append(dest)
            except Exception as e:  # noqa: BLE001
                failures += 1
                print(f"  [FAILED] {e}")
                if os.environ.get("AIGODS_DEBUG"):
                    traceback.print_exc()
                shutil.rmtree(build, ignore_errors=True)
    print(f"\nDone: {len(made)} item(s) {'planned' if a.dry_run else 'waiting in queue/pending_approval'}, {failures} failed.")
    if not a.dry_run and made:
        print("Next: pipeline.py review   then   pipeline.py approve <item_id>")
    return 1 if failures else 0


def _fmt_item(p: Path, verbose=False) -> str:
    m = queue.read_manifest(p)
    dur = m.get("duration_seconds")
    lines = [f"{m['item_id']}  [{m['kind']}, {m.get('format')}, {dur:.1f}s]" if dur else f"{m['item_id']}  [{m['kind']}]",
             f"    title:    {m['title']}",
             f"    publish:  {m['scheduled_publish_ist']} IST",
             f"    Source:   {m.get('content_source')}  | voice: {m.get('tts_source', '-')}  | music: {m.get('music_source', '-')}"
             f"{' ' + ','.join(m.get('tracks', [])[:3]) if m.get('tracks') else ''}",
             f"    video:    {p / m['video']}" if m.get("video") else f"    folder:   {p}"]
    if m.get("tts_source") == "fallback-silent":
        lines.append("    WARNING:  narration is silent (edge-tts was unreachable). Reject and regenerate.")
    if verbose:
        lines.append("    description:\n      " + m["description"].replace("\n", "\n      "))
        lines.append(f"    tags: {', '.join(m.get('tags', []))}")
        if m.get("script_lines"):
            lines.append("    script:\n      " + "\n      ".join(m["script_lines"]))
    return "\n".join(lines)


def cmd_review(a):
    config.ensure_layout()
    its = queue.items(a.state, a.channel)
    if not its:
        print(f"No items in queue/{a.state}" + (f"/{a.channel}" if a.channel else "") + ".")
        return 0
    by = {}
    for p in its:
        by.setdefault(p.parent.name, []).append(p)
    for cid, ps in by.items():
        print(f"\n== {cid}  ({len(ps)} in {a.state})")
        for p in ps:
            print(_fmt_item(p, a.verbose))
            if a.open and platform.system() == "Darwin":
                m = queue.read_manifest(p)
                subprocess.run(["open", str(p / m["video"])])
    if a.state == "pending_approval":
        print("\nApprove:  pipeline.py approve <item_id> [<item_id> …]   or   pipeline.py approve --all --channel <channel_id>")
        print("Reject:   pipeline.py reject <item_id>")
    return 0


def _select(a, state) -> list[Path]:
    if a.all:
        if not a.channel:
            raise SystemExit("--all needs --channel <channel_id> (safety).")
        return queue.items(state, a.channel)
    if not a.ids:
        raise SystemExit("Give item id(s), or --all --channel <channel_id>.")
    out = []
    for i in a.ids:
        f = queue.find(i)
        if not f:
            raise SystemExit(f"Item not found: {i}")
        st, p = f
        if st != state:
            raise SystemExit(f"{i} is in {st}, not {state}.")
        out.append(p)
    return out


def cmd_move(a, to_state):
    ps = _select(a, "pending_approval")
    if not ps:
        print("Nothing to move.")
    for p in ps:
        m = queue.read_manifest(p)
        if to_state == "approved" and m.get("tts_source") == "fallback-silent" and not a.force:
            print(f"SKIP {p.name}: silent narration (edge-tts fallback). Use --force to approve anyway.")
            continue
        d = queue.move(p, to_state)
        print(f"{to_state.upper()}: {d.name}  -> {d}")
    return 0


def cmd_upload(a):
    from aigods import uploader
    its = queue.items("approved", a.channel)
    if not its:
        print("No approved items. Nothing to upload.")
        return 0
    live = bool(a.yes)
    print(("UPLOADING (private + scheduled)" if live else "DRY RUN: nothing will be uploaded. Add --yes to upload.")
          + f" {len(its)} approved item(s)\n")
    by = {}
    for p in its:
        by.setdefault(p.parent.name, []).append(p)
    rc = 0
    for cid, ps in by.items():
        ch = config.channel_config(cid)
        tok = config.oauth_paths(cid)
        print(f"== {cid}  token: {tok['token']} ({'present' if tok['token'].exists() else 'missing, browser sign-in on first --yes run'})")
        yt = None
        if live:
            yt = uploader.youtube_client(cid)
            print(f"   signed in as: {uploader.check_channel(yt, ch)}")
        for p in ps:
            pl = uploader.plan(p)
            m = pl["manifest"]
            print(f"  {m['item_id']}: '{m['title']}'  privacy=private publishAt={pl['publish_at']} "
                  f"({m['scheduled_publish_ist']} IST)")
            if pl["in_past"]:
                if a.reschedule:
                    slot = queue.next_slot(ch, m["kind"], _today_ist(), queue.taken_slots(cid))
                    m["scheduled_publish_ist"] = slot.isoformat()
                    queue.write_manifest(p, m)
                    pl = uploader.plan(p)
                    print(f"    rescheduled to {slot.isoformat()}")
                else:
                    print("    SKIP: publish time is in the past. Re-run with --reschedule to move it to the next free slot.")
                    continue
            if not live:
                continue
            try:
                vid = uploader.upload_item(yt, p, ch)
                m = queue.read_manifest(p)
                m.update({"youtube_video_id": vid, "youtube_url": f"https://youtu.be/{vid}",
                          "uploaded_at": datetime.now(queue.IST).isoformat(timespec="seconds"),
                          "publish_at_utc": pl["publish_at"]})
                queue.write_manifest(p, m)
                d = queue.move(p, "uploaded")
                print(f"    UPLOADED https://youtu.be/{vid} (private until {m['scheduled_publish_ist']} IST) -> {d}")
            except Exception as e:  # noqa: BLE001
                rc = 1
                print(f"    FAILED: {e}")
    return rc


def cmd_doctor(a):
    ok = True

    def line(good, msg):
        nonlocal ok
        ok &= bool(good)
        print(("  OK   " if good else "  FAIL ") + msg)
    print(f"Root: {config.ROOT}\nPython: {sys.executable} {platform.python_version()}")
    line(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg + ffprobe on PATH")
    try:
        from aigods.media import video_codec_args
        print("       encoder:", video_codec_args(config.pipeline_config()["video"])[1])
    except Exception as e:  # noqa: BLE001
        line(False, f"encoder check: {e}")
    try:
        import edge_tts  # noqa: F401
        line(True, "edge-tts installed")
    except ImportError:
        line(False, "edge-tts missing: pip install edge-tts")
    try:
        from PIL import features
        line(features.check("raqm"), "Pillow libraqm (Telugu shaping): " + str(features.check("raqm")))
    except ImportError:
        line(False, "Pillow missing")
    for f in ("NotoSansTelugu-Bold.ttf", "NotoSans-Bold.ttf"):
        line((config.FONTS_DIR / f).exists(), f"font {f}")
    try:
        import googleapiclient  # noqa: F401
        import google_auth_oauthlib  # noqa: F401
        line(True, "google-api-python-client + google-auth-oauthlib")
    except ImportError:
        line(False, "Google API libs missing")
    line(config.SETTINGS_PATH.exists(), f"settings.json at {config.SETTINGS_PATH}")
    key, where = config.llm_api_key()
    if key:
        print(f"  OK   FreeLLMAPI key {config.mask(key)} from {where}")
    else:
        print("  WARN FreeLLMAPI key not found in settings.json; the offline fallback bank will be used")
    url, model = config.llm_url_and_model()
    try:
        import urllib.request
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        req = urllib.request.Request(url.replace("/chat/completions", "/models"),
                                     headers={"Authorization": f"Bearer {key or ''}"})
        with opener.open(req, timeout=8) as r:
            print(f"  OK   FreeLLMAPI reachable at {url} (HTTP {r.status}, model={model})")
    except Exception as e:  # noqa: BLE001
        print(f"  WARN FreeLLMAPI not reachable ({e}); generation will use the offline fallback bank")
    for cid in config.CHANNEL_IDS:
        p = config.oauth_paths(cid)
        tracks = len([x for x in config.music_dir(cid).glob('*') if x.is_file()]) if config.music_dir(cid).exists() else 0
        print(f"  info {cid}: oauth client={'yes' if p['client_secret'].exists() else 'no'}, "
              f"token={'yes' if p['token'].exists() else 'no'}, music files={tracks}")
    print("\nAll required checks passed." if ok else "\nSome checks failed (see FAIL lines).")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pipeline.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="generate items into pending_approval")
    g.add_argument("--channel", required=True, choices=config.CHANNEL_IDS + ["all"])
    g.add_argument("--date", help="YYYY-MM-DD (IST). Default: today")
    g.add_argument("--shorts", type=int, default=4)
    g.add_argument("--long", type=int, default=1)
    g.add_argument("--dry-run", action="store_true", help="write text plan to queue/dry_run only, no render")
    g.add_argument("--offline", action="store_true", help="skip FreeLLMAPI and use the fallback bank")
    g.add_argument("--max-seconds", type=float, help="cap duration (for quick tests)")
    r = sub.add_parser("review", help="list items")
    r.add_argument("--channel", choices=config.CHANNEL_IDS)
    r.add_argument("--state", default="pending_approval", choices=list(queue.STATES))
    r.add_argument("-v", "--verbose", action="store_true")
    r.add_argument("--open", action="store_true", help="open the videos (macOS)")
    for name in ("approve", "reject"):
        p = sub.add_parser(name)
        p.add_argument("ids", nargs="*")
        p.add_argument("--all", action="store_true")
        p.add_argument("--channel", choices=config.CHANNEL_IDS)
        p.add_argument("--force", action="store_true")
    u = sub.add_parser("upload-approved", help="dry run unless --yes")
    u.add_argument("--channel", choices=config.CHANNEL_IDS)
    u.add_argument("--yes", action="store_true", help="really upload (private, scheduled)")
    u.add_argument("--reschedule", action="store_true", help="move past publish times to the next free slot")
    sub.add_parser("doctor")
    a = ap.parse_args(argv)
    if a.cmd == "generate":
        return cmd_generate(a)
    if a.cmd == "review":
        return cmd_review(a)
    if a.cmd == "approve":
        return cmd_move(a, "approved")
    if a.cmd == "reject":
        return cmd_move(a, "rejected")
    if a.cmd == "upload-approved":
        return cmd_upload(a)
    if a.cmd == "doctor":
        return cmd_doctor(a)


if __name__ == "__main__":
    sys.exit(main())
