"""Music beds: tracks from channels/<id>/music/ looped/concatenated/faded to an exact length,
or a synthesised devotional drone when the folder is empty."""
from __future__ import annotations

import hashlib
from pathlib import Path

from . import config
from .media import ffprobe_duration, run

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".aiff", ".aif"}

ROOTS = {"flute": 146.83, "bells": 130.81, "om": 110.0, "sitar": 138.59, "veena": 123.47, "shiva": 103.83}


def list_tracks(channel_id: str) -> list[Path]:
    d = config.music_dir(channel_id)
    if not d.exists():
        return []
    return sorted(p for p in d.rglob("*") if p.suffix.lower() in AUDIO_EXT and not p.name.startswith("."))


def _seed_int(seed: str) -> int:
    return int(hashlib.sha256(seed.encode()).hexdigest(), 16)


def _synth_expr(style: str, seed: str, with_beat: bool) -> str:
    f = ROOTS.get(style, 130.81)
    s = _seed_int(seed) % 97
    drone = (f"0.20*sin(2*PI*{f}*t)*(0.7+0.3*sin(2*PI*0.08*t))"
             f"+0.12*sin(2*PI*{f*1.5:.3f}*t)*(0.6+0.4*sin(2*PI*0.11*t+1))"
             f"+0.10*sin(2*PI*{f*2:.3f}*t)*(0.6+0.4*sin(2*PI*0.07*t+2))"
             f"+0.05*sin(2*PI*{f*3:.3f}*t)*(0.5+0.5*sin(2*PI*0.05*t+3))")
    # pentatonic melody, note length L, smooth sin^2 envelope (click free)
    L = 0.9 if style in ("om", "shiva") else 0.6
    n = f"floor(t/{L})"
    k = f"mod({n}*{3 + s % 4}+floor({n}/5)*{1 + s % 3},5)"
    semis = f"if(eq({k},0),0,if(eq({k},1),2,if(eq({k},2),4,if(eq({k},3),7,9))))"
    m = f"mod(t,{L})"
    melody = f"0.16*sin(2*PI*{f*4:.3f}*pow(2,{semis}/12)*t)*pow(sin(PI*{m}/{L}),2)*(0.5+0.5*sin(2*PI*t/16))"
    expr = drone + "+" + melody
    if with_beat:
        b = 0.75
        expr += f"+0.30*sin(2*PI*(50+60*exp(-30*mod(t,{b})))*t)*exp(-9*mod(t,{b}))"
    return expr


def build_bed(channel: dict, seed: str, duration: float, out: Path, style: str = "flute") -> dict:
    """Write a stereo 48 kHz wav of exactly `duration` seconds. Returns info for the manifest."""
    fade_in = min(2.0, duration / 6)
    fade_out = min(3.5, duration / 5)
    tracks = list_tracks(channel["id"])
    if tracks:
        start = _seed_int(seed) % len(tracks)
        ordered = tracks[start:] + tracks[:start]
        chosen, total = [], 0.0
        while total < duration and len(chosen) < 24:
            t = ordered[len(chosen) % len(ordered)]
            try:
                d = ffprobe_duration(t)
            except Exception:  # noqa: BLE001
                ordered.remove(t)
                if not ordered:
                    break
                continue
            chosen.append(t)
            total += d
        if chosen:
            cmd = ["ffmpeg", "-y", "-v", "error"]
            for t in chosen:
                cmd += ["-i", str(t)]
            n = len(chosen)
            pre = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
            cat = "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[cat];"
            fil = (pre + cat + f"[cat]aloop=loop=-1:size=2e9,atrim=0:{duration:.3f},asetpts=N/SR/TB,"
                   f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d={fade_in:.2f},"
                   f"afade=t=out:st={duration - fade_out:.3f}:d={fade_out:.2f}[out]")
            run(cmd + ["-filter_complex", fil, "-map", "[out]", "-ar", "48000", "-ac", "2", "-t", f"{duration:.3f}", str(out)])
            return {"music_source": "library", "tracks": [p.name for p in chosen], "music_dir": str(config.music_dir(channel["id"]))}
    expr = _synth_expr(style, seed, with_beat=(channel["type"] == "music"))
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={duration:.3f}",
         "-af", (f"aecho=0.8:0.7:60|180:0.35|0.2,highpass=f=40,lowpass=f=9000,pan=stereo|c0=c0|c1=c0,haas=side_gain=0.8,"
                 f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d={fade_in:.2f},afade=t=out:st={duration - fade_out:.3f}:d={fade_out:.2f}"),
         "-ar", "48000", "-ac", "2", "-t", f"{duration:.3f}", str(out)])
    return {"music_source": "synth", "tracks": [], "synth_style": style,
            "note": f"channels/{channel['id']}/music/ was empty: add licensed tracks there to use real music"}
