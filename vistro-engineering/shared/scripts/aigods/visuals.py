"""Pillow graphics: backgrounds, caption frames (libraqm complex-script shaping), thumbnails."""
from __future__ import annotations

import hashlib
import math
import platform
import random
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

from . import config

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
TELUGU_RE = re.compile(r"[ఀ-౿]")
# Keep Telugu, Latin, digits, common punctuation; drop emoji/pictographs that the fonts cannot draw
_STRIP_RE = re.compile(r"[^\u0000-ɏఀ-౿ऀ-ॿ‌‍–—‘’“”…।॥]")


def raqm_ok() -> bool:
    return bool(features.check("raqm"))


def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", _STRIP_RE.sub("", s))
    return re.sub(r"(\s*\|\s*)+", " | ", s).strip(" |-")


def _font_candidates(lang: str) -> list[Path]:
    bundled = config.FONTS_DIR
    if lang == "te":
        c = [bundled / "NotoSansTelugu-Bold.ttf"]
        if platform.system() == "Darwin":
            c += [Path("/System/Library/Fonts/KohinoorTelugu.ttc"),
                  Path("/System/Library/Fonts/Supplemental/Telugu Sangam MN.ttc")]
        c += [Path("/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf")]
    else:
        c = [bundled / "NotoSans-Bold.ttf"]
        if platform.system() == "Darwin":
            c += [Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"), Path("/System/Library/Fonts/Helvetica.ttc")]
        c += [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
    return c


def load_font(lang: str, size: int) -> ImageFont.FreeTypeFont:
    if lang == "te" and not raqm_ok():
        raise SystemExit(
            "Pillow is missing libraqm, so Telugu captions would render with broken glyph shaping.\n"
            "Fix on macOS:  brew install fribidi libraqm   (Pillow wheels load fribidi at runtime)\n"
            "If still False: /usr/local/bin/python3 -m pip install --upgrade --force-reinstall Pillow\n"
            "Last resort (build against Homebrew raqm): /usr/local/bin/python3 -m pip install --force-reinstall --no-binary Pillow Pillow\n"
            "Check:  /usr/local/bin/python3 -c \"from PIL import features; print(features.check('raqm'))\"")
    layout = ImageFont.Layout.RAQM if raqm_ok() else ImageFont.Layout.BASIC
    for p in _font_candidates(lang):
        if p.exists():
            return ImageFont.truetype(str(p), size, layout_engine=layout)
    raise SystemExit(f"No font found for language '{lang}'. Put a TTF in {config.FONTS_DIR}")


def text_font_for(s: str, size: int):
    return load_font("te" if TELUGU_RE.search(s) else "en", size)


def wrap(text: str, font, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def split_cues(cues: list[dict], font, max_w: int, max_lines: int) -> list[dict]:
    """Split cues whose wrapped text exceeds max_lines into timed sub-cues (by character share)."""
    out = []
    for c in cues:
        lines = wrap(c["text"], font, max_w)
        if len(lines) <= max_lines:
            out.append(dict(c, lines=lines))
            continue
        chunks = [lines[i:i + max_lines] for i in range(0, len(lines), max_lines)]
        total = sum(len(" ".join(ch)) for ch in chunks)
        t = c["start"]
        for ch in chunks:
            d = (c["end"] - c["start"]) * len(" ".join(ch)) / total
            out.append({"start": round(t, 3), "end": round(t + d, 3), "text": " ".join(ch), "lines": ch})
            t += d
    return out


# ---------------------------------------------------------------- backgrounds

def _rng(seed: str) -> random.Random:
    return random.Random(int(hashlib.sha256(seed.encode()).hexdigest(), 16))


def _cover(img: Image.Image, w: int, h: int) -> Image.Image:
    s = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def _vignette(w: int, h: int, strength: float = 0.55) -> Image.Image:
    small = Image.new("L", (256, 256), 0)
    px = small.load()
    for y in range(256):
        for x in range(256):
            d = math.hypot((x - 127.5) / 127.5, (y - 127.5) / 127.5) / math.sqrt(2)
            px[x, y] = int(255 * min(1.0, max(0.0, (d - 0.35) / 0.65)) ** 1.6 * strength)
    return small.resize((w, h), Image.BICUBIC)


def generated_background(w: int, h: int, seed: str, accent=(255, 180, 70)) -> Image.Image:
    """Radial saffron-to-maroon gradient with a glowing mandala."""
    r = _rng(seed)
    hue_shift = r.choice([(90, 10, 30), (40, 10, 70), (20, 30, 80), (80, 30, 10)])
    sw, sh = max(1, w // 8), max(1, h // 8)
    g = Image.new("RGB", (sw, sh))
    px = g.load()
    cx, cy = sw / 2, sh * 0.42
    maxd = math.hypot(sw, sh) / 1.6
    for y in range(sh):
        for x in range(sw):
            d = min(1.0, math.hypot(x - cx, y - cy) / maxd)
            k = (1 - d) ** 1.8
            px[x, y] = tuple(int(hue_shift[i] * (1 - k) * 0.6 + accent[i] * k * 0.85) for i in range(3))
    bg = g.resize((w, h), Image.BICUBIC)
    # mandala
    m = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    mx, my = w / 2, h * 0.42
    base = min(w, h) * 0.42
    petals = r.choice([8, 12, 16, 24])
    for ring in range(6):
        rad = base * (0.25 + ring * 0.15)
        a = 70 - ring * 8
        lw = max(2, int(min(w, h) / 400))
        d.ellipse([mx - rad, my - rad, mx + rad, my + rad], outline=(255, 230, 170, a), width=lw)
        for p in range(petals):
            ang = 2 * math.pi * p / petals + ring * 0.2
            px_, py_ = mx + rad * math.cos(ang), my + rad * math.sin(ang)
            pr = rad * 0.18
            d.ellipse([px_ - pr, py_ - pr, px_ + pr, py_ + pr], outline=(255, 220, 150, a), width=lw)
    glow = m.filter(ImageFilter.GaussianBlur(min(w, h) / 150))
    bg = bg.convert("RGBA")
    bg.alpha_composite(glow)
    bg.alpha_composite(m)
    # sparkles
    sp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    for _ in range(220):
        x, y = r.random() * w, r.random() * h
        s = r.random() * min(w, h) / 500 + 1
        sd.ellipse([x - s, y - s, x + s, y + s], fill=(255, 240, 200, int(80 + 120 * r.random())))
    bg.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1.5)))
    return bg.convert("RGB")


def make_background(channel: dict, seed: str, w: int, h: int, out: Path) -> dict:
    """Oversized (+8%) background for slow drift. Uses channels/<id>/assets/backgrounds/* if present."""
    W, H = int(w * 1.08) // 2 * 2, int(h * 1.08) // 2 * 2
    folder = config.assets_dir(channel["id"]) / "backgrounds"
    imgs = sorted(p for p in folder.rglob("*") if p.suffix.lower() in IMG_EXT) if folder.exists() else []
    if imgs:
        pick = imgs[int(hashlib.sha256(seed.encode()).hexdigest(), 16) % len(imgs)]
        img = _cover(Image.open(pick).convert("RGB"), W, H)
        info = {"background_source": "asset", "background_file": pick.name}
    else:
        img = generated_background(W, H, seed, tuple(channel.get("accent_color", (255, 180, 70))))
        info = {"background_source": "generated"}
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.composite(dark, img, _vignette(W, H))
    img.save(out, optimize=False, compress_level=1)
    return info


# ---------------------------------------------------------------- caption frames

def _draw_block(img, lines, font, center_y, box=True, fill=(255, 255, 255), stroke=(20, 8, 0), pad=None):
    d = ImageDraw.Draw(img)
    W = img.width
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 1.18)
    total_h = lh * len(lines)
    widths = [font.getlength(l) for l in lines]
    pad = pad or int(font.size * 0.45)
    top = int(center_y - total_h / 2)
    if box and lines:
        bw = max(widths) + pad * 2
        d.rounded_rectangle([W / 2 - bw / 2, top - pad * 0.6, W / 2 + bw / 2, top + total_h + pad * 0.6],
                            radius=int(font.size * 0.4), fill=(0, 0, 0, 120))
    sw = max(2, font.size // 14)
    for i, l in enumerate(lines):
        x = W / 2 - widths[i] / 2
        y = top + i * lh + (lh - (asc + desc)) / 2
        d.text((x, y), l, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)


def caption_frames(cues, size, lang, title, workdir: Path, kind: str, accent=(255, 196, 80)) -> tuple[Path, list[dict]]:
    """Render one transparent full-frame PNG per cue (plus gaps) and an ffconcat list. Returns (list_path, cues)."""
    W, H = size
    vertical = H > W
    cap_size = int(W * (0.052 if lang == "te" else 0.056)) if vertical else int(H * 0.06)
    font = load_font(lang, cap_size)
    max_w = int(W * 0.84) if vertical else int(W * 0.7)
    cues = split_cues(cues, font, max_w, 3 if vertical else 2)
    title = clean_text(title.split("|")[0] if len(title.split("|")[0].strip()) >= 8 else title)
    tfont = text_font_for(title, int(W * 0.05) if vertical else int(H * 0.045))
    tlines = wrap(title, tfont, int(W * 0.86))[:2] if vertical else []
    wm_font = load_font("en", int(min(W, H) * 0.022))
    cap_y = H * 0.70 if vertical else H * 0.83
    fdir = workdir / "_frames"
    fdir.mkdir(parents=True, exist_ok=True)

    def base():
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if tlines:
            _draw_block(im, tlines, tfont, H * 0.13, box=True, fill=accent)
        return im

    blank = fdir / "blank.png"
    base().save(blank, compress_level=1)
    entries, t = [], 0.0
    for i, c in enumerate(cues):
        if c["start"] > t + 0.01:
            entries.append((blank, c["start"] - t))
        im = base()
        _draw_block(im, c["lines"], font, cap_y)
        p = fdir / f"cap_{i:04d}.png"
        im.save(p, compress_level=1)
        entries.append((p, c["end"] - c["start"]))
        t = c["end"]
    entries.append((blank, 3600.0))  # tail; output is trimmed with -t
    lst = workdir / "captions.ffconcat"
    with open(lst, "w", encoding="utf-8") as f:
        f.write("ffconcat version 1.0\n")
        for p, d in entries:
            f.write(f"file '{_ffq(p)}'\nduration {max(d, 0.034):.3f}\n")
        f.write(f"file '{_ffq(blank)}'\n")
    return lst, cues


def _ffq(p: Path) -> str:
    # absolute path, single quotes escaped for the ffconcat format
    return p.resolve().as_posix().replace("'", "'\\''")


def music_overlay(size, title, hook, workdir: Path, accent) -> Path:
    W, H = size
    vertical = H > W
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    title = clean_text(title)
    tfont = text_font_for(title, int(W * 0.055) if vertical else int(H * 0.05))
    _draw_block(im, wrap(title, tfont, int(W * 0.86))[:3], tfont, H * (0.14 if vertical else 0.12), box=True, fill=accent)
    hook = clean_text(hook)
    if hook:
        hf = text_font_for(hook, int(W * 0.04) if vertical else int(H * 0.04))
        _draw_block(im, wrap(hook, hf, int(W * 0.8))[:2], hf, H * (0.86 if vertical else 0.30), box=False)
    p = workdir / "overlay.png"
    im.save(p, compress_level=1)
    return p


def thumbnail(bg_png: Path, title: str, out: Path, accent):
    img = _cover(Image.open(bg_png).convert("RGB"), 1280, 720).convert("RGBA")
    title = clean_text(title)
    f = text_font_for(title, 84)
    lines = wrap(title, f, 1120)[:3]
    while len(wrap(title, f, 1120)) > 3 and f.size > 48:
        f = text_font_for(title, f.size - 6)
        lines = wrap(title, f, 1120)[:3]
    _draw_block(img, lines, f, 360, box=True, fill=accent)
    img.convert("RGB").save(out, "JPEG", quality=90)
