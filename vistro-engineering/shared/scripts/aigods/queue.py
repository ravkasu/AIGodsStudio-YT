"""Approval queue: queue/<state>/<channel>/<item_id>/manifest.json"""
from __future__ import annotations

import json
import shutil
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config

IST = ZoneInfo("Asia/Kolkata")
STATES = {"pending_approval": config.PENDING, "approved": config.APPROVED,
          "uploaded": config.UPLOADED, "rejected": config.REJECTED}


def read_manifest(item_dir: Path) -> dict:
    with open(item_dir / "manifest.json", "r", encoding="utf-8") as f:
        return json.load(f)


def write_manifest(item_dir: Path, m: dict):
    tmp = item_dir / "manifest.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)
    tmp.replace(item_dir / "manifest.json")


def items(state: str, channel: str | None = None) -> list[Path]:
    base = STATES[state]
    chans = [channel] if channel else sorted(p.name for p in base.iterdir() if p.is_dir()) if base.exists() else []
    out = []
    for c in chans:
        d = base / c
        if d.exists():
            out += sorted(p for p in d.iterdir() if (p / "manifest.json").exists())
    return out


def find(item_id: str) -> tuple[str, Path] | None:
    for st in STATES:
        for p in items(st):
            if p.name == item_id:
                return st, p
    return None


def taken_slots(channel: str) -> set[str]:
    s = set()
    for st in ("pending_approval", "approved", "uploaded"):
        for p in items(st, channel):
            try:
                s.add(read_manifest(p).get("scheduled_publish_ist", ""))
            except Exception:  # noqa: BLE001
                pass
    return s


def next_slot(ch: dict, kind: str, day: date, taken: set[str]) -> datetime:
    slots = ch["short_slots_ist"] if kind == "short" else ch["long_slots_ist"]
    now = datetime.now(IST) + timedelta(minutes=30)
    for add in range(0, 30):
        d = day + timedelta(days=add)
        for s in slots:
            hh, mm = map(int, s.split(":"))
            dt = datetime.combine(d, time(hh, mm), IST)
            key = dt.isoformat()
            if key not in taken and dt > now:
                taken.add(key)
                return dt
    raise RuntimeError("no free slot in the next 30 days")


def move(item_dir: Path, to_state: str) -> Path:
    channel = item_dir.parent.name
    dest = STATES[to_state] / channel / item_dir.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        raise RuntimeError(f"{dest} already exists")
    shutil.move(str(item_dir), str(dest))
    m = read_manifest(dest)
    m["approval_status"] = to_state
    m.setdefault("history", []).append({"state": to_state, "at": datetime.now(IST).isoformat(timespec="seconds")})
    write_manifest(dest, m)
    return dest
