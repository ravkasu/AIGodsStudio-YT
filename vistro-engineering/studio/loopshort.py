#!/usr/bin/env python3
"""Turn one AI video clip (Gemini/Veo, Kling...) into a finished Short.

  forward + reversed (ping-pong) until it reaches --seconds, upscale to 1080 or 4K,
  Sanskrit + English captions with fades, optional music with fade-out.

Usage:
  python3 loopshort.py input/clip.mp4 output/short.mp4 --seconds 20 --size 4k \
      --captions shorts/01-shiva-neelkanth/captions.json [--music music/song.mp3]

captions.json: [{"text": "ॐ नमः शिवाय", "sub": "Om Namah Shivaya", "start": 0.5, "end": 6.5}, ...]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
SIZES = {"4k": (2160, 3840), "1080": (1080, 1920)}
DEVA = ROOT / "fonts/TiroDevanagariSanskrit.ttf"
LATIN = ROOT / "fonts/Cinzel.ttf"


def probe_duration(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def fit_font(path: Path, text: str, size: int, maxw: int, weight: str | None = None):
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    while True:
        f = ImageFont.truetype(str(path), size)
        if weight:
            try:
                f.set_variation_by_name(weight)
            except Exception:
                pass
        if size <= 12 or probe.textlength(text, font=f) <= maxw:
            return f
        size = int(size * 0.94)


def caption_png(c: dict, W: int, H: int, out: Path, y: float):
    """Full-frame transparent PNG: gold Devanagari line + white subtitle, soft glow."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    top = int(y * H)
    lines = []
    if c.get("text"):
        lines.append((c["text"], DEVA, int(0.085 * W), (255, 230, 168), None))
    if c.get("sub"):
        lines.append((c["sub"], LATIN, int(0.042 * W), (255, 255, 255), "Bold"))
    for text, font_path, size, col, weight in lines:
        f = fit_font(font_path, text, size, int(0.86 * W), weight)
        w = dr.textlength(text, font=f)
        dr.text(((W - w) / 2, top), text, font=f, fill=col + (255,),
                stroke_width=max(2, f.size // 14), stroke_fill=(15, 6, 0, 230))
        top += int(f.size * 1.45)
    a = im.split()[3]
    glow = a.filter(ImageFilter.GaussianBlur(W / 90)).point(lambda v: int(v * 0.55))
    base = Image.new("RGBA", (W, H), (255, 140, 40, 0))
    base.putalpha(glow)
    Image.alpha_composite(base, im).save(out)


def build(clip: Path, out: Path, seconds: float, size: str, captions: list, music: Path | None,
          y: float, fade: float = 0.45):
    W, H = SIZES[size]
    dur = probe_duration(clip)
    reps = max(1, int(-(-seconds // max(dur * 2 - 0.1, 0.5))))  # ping-pong pairs needed
    tmp = Path(tempfile.mkdtemp(prefix="loopshort-"))
    inputs = ["-i", str(clip)]
    for k, c in enumerate(captions):
        p = tmp / f"cap{k}.png"
        caption_png(c, W, H, p, float(c.get("y", y)))
        inputs += ["-loop", "1", "-t", f"{seconds}", "-i", str(p)]
    mi = None
    if music:
        mi = 1 + len(captions)
        inputs += ["-i", str(music)]

    # cover-fit to 9:16 at a working size, then ping-pong (drop the repeated frame at each turn)
    fc = [f"[0:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H},setsar=1,format=yuv420p,split=2[f][r0]",
          "[r0]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r]",
          "[f][r]concat=n=2:v=1:a=0,split=2[pp][pp2]"]
    if reps > 1:
        fc[-1] = "[f][r]concat=n=2:v=1:a=0[pp]"
        fc.append(f"[pp]loop=loop={reps - 1}:size=32767:start=0,setpts=N/30/TB[pp2]")
        last = "pp2"
    else:
        fc[-1] = "[f][r]concat=n=2:v=1:a=0[pp2]"
        last = "pp2"
    fc.append(f"[{last}]trim=0:{seconds},setpts=PTS-STARTPTS,unsharp=5:5:0.6[v0]")
    cur = "v0"
    for k, c in enumerate(captions):
        a, b = float(c["start"]), float(c["end"])
        fc.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a}:d={fade}:alpha=1,"
                  f"fade=t=out:st={b - fade}:d={fade}:alpha=1[c{k}]")
        fc.append(f"[{cur}][c{k}]overlay=0:0:enable='between(t,{a},{b})'[v{k + 1}]")
        cur = f"v{k + 1}"
    fc.append(f"[{cur}]format=yuv420p[vout]")
    maps = ["-map", "[vout]"]
    if mi is not None:
        fc.append(f"[{mi}:a]atrim=0:{seconds},afade=t=in:d=0.5,afade=t=out:st={seconds - 2}:d=2[aout]")
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "320k"]
    out.parent.mkdir(parents=True, exist_ok=True)
    crf = "16" if size == "4k" else "18"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), *maps,
                    "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-r", "30",
                    "-t", f"{seconds}", "-movflags", "+faststart", str(out)], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--size", choices=SIZES, default="4k")
    ap.add_argument("--captions", type=Path)
    ap.add_argument("--music", type=Path)
    ap.add_argument("--y", type=float, default=0.07, help="caption top, fraction of height")
    a = ap.parse_args()
    caps = json.loads(a.captions.read_text()) if a.captions else []
    build(a.clip, a.out, a.seconds, a.size, caps, a.music, a.y)
    print(a.out)


if __name__ == "__main__":
    main()
