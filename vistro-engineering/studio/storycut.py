#!/usr/bin/env python3
"""Cut a narrated story Short from per-shot clips or stills + a voiceover.

  python3 storycut.py shorts/03-gita-kurukshetra/story.json out.mp4 [--size 1080|4k]

story.json:
{"voice": "voice_te.wav", "voice_start": 0.4, "tail": 1.2,
 "shots": [{"src": "clips/shot1.mp4", "end": 6.2, "move": "none",
            "te": "...", "en": "..."}, ...]}
 - paths are relative to story.json
 - optional top-level "caption_y" (default 0.60), "te_fill" [r,g,b], "en_scale"
 - "end" is when the shot ends on the timeline; the last shot runs to voice end + tail
 - "src" may be a video (used as is, cover-fit) or an image (animated with "move":
   push | pull | pan_lr | pan_rl | crane_up | tilt_down)
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
SIZES = {"4k": (2160, 3840), "1080": (1080, 1920)}
TE = ROOT / "fonts/NotoSansTelugu-Bold.ttf"
LATIN = ROOT / "fonts/Cinzel.ttf"
FPS = 30
XF = 0.5  # crossfade between shots


def dur(p: Path) -> float:
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True, check=True)
    return float(o.stdout)


def ease(x: float) -> float:
    return x * x * (3 - 2 * x)


def still_frames(img: Path, W: int, H: int, seconds: float, move: str, out: Path):
    """Smooth sub-pixel camera move on a still (PIL affine), piped to ffmpeg."""
    src = Image.open(img).convert("RGB")
    s = max(W / src.width, H / src.height)
    base = src.resize((round(src.width * s * 1.25), round(src.height * s * 1.25)), Image.LANCZOS)
    bw, bh = base.size
    n = round(seconds * FPS)
    # (zoom_start, zoom_end, cx0, cy0, cx1, cy1) — zoom 1 = full frame of base at 1/1.25
    z0, z1, c0, c1 = {
        "push": (1.0, 1.18, (0.5, 0.5), (0.5, 0.45)),
        "pull": (1.22, 1.0, (0.5, 0.42), (0.5, 0.5)),
        "pan_lr": (1.12, 1.12, (0.40, 0.5), (0.60, 0.5)),
        "pan_rl": (1.12, 1.12, (0.60, 0.5), (0.40, 0.5)),
        "crane_up": (1.15, 1.02, (0.5, 0.62), (0.5, 0.45)),
        "tilt_down": (1.1, 1.1, (0.5, 0.42), (0.5, 0.58)),
        "face": (1.05, 1.30, (0.5, 0.48), (0.48, 0.36)),
    }[move]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", str(out)],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = ease(i / max(n - 1, 1))
        z = z0 + (z1 - z0) * t
        cx = (c0[0] + (c1[0] - c0[0]) * t) * bw
        cy = (c0[1] + (c1[1] - c0[1]) * t) * bh
        vw, vh = W * 1.25 / z, H * 1.25 / z  # view size in base pixels
        x0 = min(max(cx - vw / 2, 0), bw - vw)
        y0 = min(max(cy - vh / 2, 0), bh - vh)
        k = vw / W
        fr = base.transform((W, H), Image.AFFINE, (k, 0, x0, 0, k, y0), resample=Image.BICUBIC)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    ff.wait()


def video_seg(src: Path, W: int, H: int, seconds: float, out: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf",
                    f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                    f"crop={W}:{H},setsar=1,format=yuv420p", "-t", f"{seconds}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", str(out)], check=True)


def wrap(text: str, font, maxw: int, dr, splitter: str = r"[.,:!]+\s*") -> list[str]:
    lines = []
    for part in [p.strip() for p in re.split(splitter, text) if p.strip()]:
        cur = ""
        for w in part.split():
            t = (cur + " " + w).strip()
            if cur and dr.textlength(t, font=font) > maxw:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def caption_png(te: str, en: str, W: int, H: int, out: Path, y: float = 0.60,
                te_fill=(255, 226, 150), en_scale: float = 1.0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    ft = ImageFont.truetype(str(TE), int(0.058 * W))
    fe = ImageFont.truetype(str(LATIN), int(0.034 * W * en_scale))
    try:
        fe.set_variation_by_name("Bold")
    except Exception:
        pass
    top = int(y * H)
    for line in wrap(te, ft, int(0.88 * W), dr):
        w = dr.textlength(line, font=ft)
        dr.text(((W - w) / 2, top), line, font=ft, fill=(*te_fill, 255),
                stroke_width=max(2, ft.size // 12), stroke_fill=(20, 8, 0, 235))
        top += int(ft.size * 1.55)
    top += int(ft.size * 0.15)
    for line in wrap(en, fe, int(0.86 * W), dr, r"(?<=[.!])\s+"):
        w = dr.textlength(line, font=fe)
        dr.text(((W - w) / 2, top), line, font=fe, fill=(255, 255, 255, 255),
                stroke_width=max(2, fe.size // 10), stroke_fill=(10, 5, 0, 235))
        top += int(fe.size * 1.4)
    a = im.split()[3]
    glow = a.filter(ImageFilter.GaussianBlur(W / 80)).point(lambda v: int(v * 0.6))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade.putalpha(glow)
    Image.alpha_composite(shade, im).save(out)


def build(story_path: Path, out: Path, size: str):
    W, H = SIZES[size]
    st = json.loads(story_path.read_text())
    d = story_path.parent
    voice = d / st["voice"]
    v0 = float(st.get("voice_start", 0.4))
    total = v0 + dur(voice) + float(st.get("tail", 1.2))
    shots = st["shots"]
    tmp = Path(tempfile.mkdtemp(prefix="storycut-"))
    starts, segs = [], []
    t = 0.0
    for i, s in enumerate(shots):
        end = total if i == len(shots) - 1 else float(s["end"])
        length = end - t + (XF if i < len(shots) - 1 else 0)
        src = d / s["src"]
        seg = tmp / f"seg{i}.mp4"
        if src.suffix.lower() in (".mp4", ".mov", ".webm"):
            video_seg(src, W, H, length, seg)
        else:
            still_frames(src, W, H, length, s.get("move", "push"), seg)
        starts.append((t, end))
        segs.append((seg, length))
        caption_png(s.get("te", ""), s.get("en", ""), W, H, tmp / f"cap{i}.png",
                    float(s.get("y", st.get("caption_y", 0.60))),
                    tuple(st.get("te_fill", (255, 226, 150))), float(st.get("en_scale", 1.0)))
        t = end
        print("shot", i + 1, f"{starts[-1][0]:.2f}-{end:.2f}", flush=True)

    inputs, fc = [], []
    for seg, _ in segs:
        inputs += ["-i", str(seg)]
    n = len(segs)
    for i in range(n):
        inputs += ["-loop", "1", "-t", f"{total}", "-i", str(tmp / f'cap{i}.png')]
    inputs += ["-i", str(voice)]
    cur, acc = "0:v", segs[0][1]
    for i in range(1, n):
        off = acc - XF
        fc.append(f"[{cur}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        cur = f"x{i}"
        acc = off + segs[i][1]
    for i, (a, b) in enumerate(starts):
        a2 = a + (0.25 if i else 0.3)
        b2 = b - 0.1 if i < n - 1 else total - 0.6
        fd = 0.35
        fc.append(f"[{n + i}:v]format=rgba,fade=t=in:st={a2:.2f}:d={fd}:alpha=1,"
                  f"fade=t=out:st={b2 - fd:.2f}:d={fd}:alpha=1[c{i}]")
        fc.append(f"[{cur}][c{i}]overlay=0:0:enable='between(t,{a2:.2f},{b2:.2f})'[o{i}]")
        cur = f"o{i}"
    fc.append(f"[{cur}]fade=t=in:d=0.4,fade=t=out:st={total - 0.8:.2f}:d=0.8,format=yuv420p[vout]")
    ms = int(v0 * 1000)
    fc.append(f"[{2 * n}:a]adelay={ms}|{ms},apad,atrim=0:{total:.3f},"
              f"aresample=48000,pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    out.parent.mkdir(parents=True, exist_ok=True)
    br = ["-b:v", "9M", "-maxrate", "10M", "-bufsize", "20M"] if size == "4k" else ["-b:v", "5M", "-maxrate", "6M", "-bufsize", "12M"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", *br,
                    "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{total:.3f}",
                    "-movflags", "+faststart", str(out)], check=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--size", choices=SIZES, default="1080")
    a = ap.parse_args()
    print(build(a.story, a.out, a.size))
