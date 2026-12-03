"""Compose frames for a scene and encode them with FFmpeg (in parallel segments)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import layers as L
from .art import Art
from .util import TAU, resize, rgb, tileable_fbm

ROOT = Path(__file__).resolve().parent.parent
SIZES = {"4k": (2160, 3840), "1080": (1080, 1920), "preview": (540, 960),
         # 16:9 landscape (YouTube long-form)
         "4k-wide": (3840, 2160), "1080-wide": (1920, 1080), "preview-wide": (960, 540)}


class Scene:
    def __init__(self, scene: dict, size: str = "4k"):
        self.scene = scene
        self.W, self.H = SIZES[size]
        self.fps = int(scene.get("fps", 30))
        self.duration = float(scene.get("duration", 18))
        self.frames = int(round(self.duration * self.fps))
        W, H = self.W, self.H
        self.ctx = L.Ctx(W, H, int(scene.get("seed", 7)))
        self.ctx.duration, self.ctx.fps = self.duration, self.fps
        self.layers = [L.build(s, self.ctx) for s in scene.get("layers", [])]
        self.art = Art(scene["art"], ROOT, W, H) if scene.get("art") else None
        self.flash = scene.get("flash")
        self.reflection = scene.get("reflection")
        if self.reflection:
            self.ripple_tex = tileable_fbm(256, cells=8, seed=5)
        g = scene.get("grade", {})
        self.exposure = float(g.get("exposure", 1.0))
        self.knee = float(g.get("knee", 0.75))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx / W - 0.5) * 1.0) ** 2 + ((yy / H - 0.5) * 0.9) ** 2)
        self.vignette = (1 - float(g.get("vignette", 0.55)) * np.clip(r / 0.72, 0, 1) ** 2.2)[..., None]
        rng = np.random.default_rng(3)
        gs = float(g.get("grain", 0.018))
        self.grain = [(rng.standard_normal((H // 2, W // 2)).astype(np.float32) * gs) for _ in range(4)]
        self.texts = [self._text(t) for t in scene.get("text", [])]
        self.camera = scene.get("camera", {"breathe": 0.02})

    # --- text --------------------------------------------------------------------------------
    def _text(self, t: dict):
        W, H = self.W, self.H
        font_path = ROOT / t.get("font", self.scene.get("font", "fonts/Cinzel.ttf"))
        size = int(float(t.get("size", 0.06)) * W)
        font = ImageFont.truetype(str(font_path), size)
        try:
            font.set_variation_by_name(t.get("weight", "Bold"))
        except Exception:
            pass
        lines = t["text"].split("\n")
        probe = ImageDraw.Draw(Image.new("L", (1, 1)))
        while size > 12 and max(probe.textlength(l, font=font) for l in lines) > 0.84 * W:
            size = int(size * 0.94)
            font = ImageFont.truetype(str(font_path), size)
            try:
                font.set_variation_by_name(t.get("weight", "Bold"))
            except Exception:
                pass
        im = Image.new("RGBA", (W, int(size * 1.35 * len(lines) + size)), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        col = tuple(int(c * 255) for c in np.clip(rgb(t.get("color", "#ffe8b0")), 0, 1))
        y = size * 0.3
        for line in lines:
            w = dr.textlength(line, font=font)
            dr.text(((W - w) / 2, y), line, font=font, fill=col + (255,),
                    stroke_width=max(2, size // 14), stroke_fill=(10, 5, 0, 200))
            y += size * 1.35
        glow = im.split()[3].resize((W // 8, im.height // 8), Image.BOX).resize(im.size, Image.BILINEAR)
        g = np.asarray(glow, np.float32)[..., None] / 255 * 0.5
        arr = np.asarray(im, np.float32) / 255
        top = int(float(t.get("y", 0.14)) * H)
        return {"rgb": arr[..., :3], "a": arr[..., 3:], "glow": g, "glow_c": rgb(t.get("glow", "#ff9a30")),
                "y": top, "start": float(t.get("start", 0.3)), "end": float(t.get("end", 4.0))}

    def _draw_texts(self, img: np.ndarray, sec: float):
        for t in self.texts:
            if not (t["start"] <= sec <= t["end"]):
                continue
            f = min(1, (sec - t["start"]) / 0.5, (t["end"] - sec) / 0.5)
            h = t["rgb"].shape[0]
            y0 = t["y"]
            y1 = min(self.H, y0 + h)
            reg = img[y0:y1]
            a = t["a"][: y1 - y0] * f
            reg += t["glow"][: y1 - y0] * t["glow_c"] * f
            img[y0:y1] = reg * (1 - a) + t["rgb"][: y1 - y0] * a

    # --- reflection ----------------------------------------------------------------------
    def _reflect(self, img: np.ndarray, phase: float) -> np.ndarray:
        r = self.reflection
        H, W = self.H, self.W
        hy = int(float(r.get("horizon", 0.82)) * H)
        n = H - hy
        rows = np.arange(n)
        src = np.clip(hy - 1 - rows, 0, H - 1)
        depth = (rows / max(n, 1)).astype(np.float32)
        amp = float(r.get("ripple", 0.006)) * W
        loops = int(r.get("loops", 3))
        off = (amp * (0.3 + depth) * np.sin(TAU * (rows / (H * 0.012) * (1 - 0.6 * depth) - loops * phase))
               ).astype(np.int64)
        X = np.clip(np.arange(W)[None, :] + off[:, None], 0, W - 1)
        refl = img[src[:, None], X]
        rv = (rows[:, None] * 256 // max(n, 1) * 2 + int(phase * 256 * 2))
        shimmer = self.ripple_tex[rv % 256, (np.arange(W)[None, :] * 256 // W) % 256]
        k = float(r.get("strength", 0.55)) * (1 - 0.65 * depth)[:, None] * (0.75 + 0.5 * shimmer)
        tint = rgb(r.get("tint", "#8090a0"))
        water = rgb(r.get("water", "#020306"))
        img[hy:] = water + refl * k[..., None] * tint
        return img

    # --- frame -----------------------------------------------------------------------------
    def frame(self, i: int) -> np.ndarray:
        W, H = self.W, self.H
        phase = (i % self.frames) / self.frames
        sec = i / self.fps
        acc = {g: {"low": None, "half": None} for g in ("back", "front", "after")}
        for layer in self.layers:
            k = layer.factor(sec)
            if k <= 1e-3:
                continue
            for key, arr in layer.render(phase) if not getattr(layer, "timed", False) else layer.render_t(phase, sec):
                if k != 1.0:
                    arr = arr * k
                cur = acc[layer.group][key]
                acc[layer.group][key] = arr if cur is None else cur + arr
        if self.art is not None and self.art.glow_half is not None:
            h = acc["back"]["half"]
            acc["back"]["half"] = self.art.glow_half if h is None else h + self.art.glow_half

        def up(group):
            low, half = acc[group]["low"], acc[group]["half"]
            if low is None and half is None:
                return None
            hw, hh = self.ctx.res["half"]
            s = np.zeros((hh, hw, 3), np.float32)
            if low is not None:
                s += L.upscale(low, hw, hh)
            if half is not None:
                s += half
            return L.upscale(s, W, H)

        img = up("back")
        if img is None:
            img = np.zeros((H, W, 3), np.float32)
        if self.art is not None:
            img = self.art.composite(img, sec)
        front = up("front")
        if front is not None:
            img += front
        if self.reflection:
            img = self._reflect(img, phase)
        after = up("after")
        if after is not None:
            img += after
        if self.flash:
            f = self.flash
            e = L.envelope(sec, f["times"], float(f.get("decay", 0.25)), True)
            if e > 1e-3:
                img = img * (1 + float(f.get("amount", 0.6)) * e) + rgb(f.get("color", "#b0c0ff")) * (0.06 * e)
        # grade: exposure, soft highlight roll-off, vignette, grain
        img *= self.exposure
        k = self.knee
        over = img > k
        img[over] = k + (1 - k) * (1 - np.exp(-(img[over] - k) / (1 - k)))
        img *= self.vignette
        g = self.grain[i % 4]
        img += np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
        self._draw_texts(img, i / self.fps)
        out = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        z = float(self.camera.get("breathe", 0.02)) * (0.5 - 0.5 * np.cos(TAU * phase))
        push = float(self.camera.get("push", 0.0))
        if push:
            u = min(1.0, sec / self.duration)
            z += push * (u * u * (3 - 2 * u) * 0.3 + u * 0.7)
        if z > 1e-4:
            im = Image.fromarray(out)
            cw, ch = W / (1 + z), H / (1 + z)
            l, t = (W - cw) / 2, (H - ch) * float(self.camera.get("focus_y", 0.5))
            out = np.asarray(im.resize((W, H), Image.BICUBIC, box=(l, t, l + cw, t + ch)))
        return out


# --- encoding --------------------------------------------------------------------------------
_SCENE = None


def _init(scene, size):
    global _SCENE
    _SCENE = Scene(scene, size)


def _segment(args):
    a, b, path, crf = args
    s = _SCENE
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{s.W}x{s.H}", "-r", str(s.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(s.frame(i).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on {path}")
    return path


def render(scene_path: Path, out: Path, size: str = "4k", workers: int | None = None,
           seconds: float | None = None, music: Path | None = None) -> Path:
    scene = json.loads(Path(scene_path).read_text())
    if seconds:
        scene = dict(scene, duration=seconds)
    fps = int(scene.get("fps", 30))
    total = int(round(float(scene.get("duration", 18)) * fps))
    workers = workers or max(1, min(os.cpu_count() or 2, 8))
    crf = 16 if size.startswith("4k") else 18
    tmp = Path(tempfile.mkdtemp(prefix="godfx-"))
    try:
        cuts = np.linspace(0, total, workers + 1).astype(int)
        jobs = [(int(cuts[k]), int(cuts[k + 1]), str(tmp / f"seg{k:02d}.mp4"), crf)
                for k in range(workers) if cuts[k + 1] > cuts[k]]
        with ProcessPoolExecutor(len(jobs), initializer=_init, initargs=(scene, size)) as ex:
            segs = list(ex.map(_segment, jobs))
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{s}'\n" for s in segs))
        silent = tmp / "silent.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", str(silent)], check=True)
        out.parent.mkdir(parents=True, exist_ok=True)
        dur = total / fps
        if music is not None:
            fo = max(0.0, dur - 2)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(music),
                            "-filter_complex", f"[1:a]atrim=0:{dur},afade=t=in:d=0.5,afade=t=out:st={fo}:d=2[a]",
                            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                            "-shortest", "-movflags", "+faststart", str(out)], check=True)
        else:
            shutil.copy(silent, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def still(scene_path: Path, out: Path, size: str = "preview", at: float = 2.0) -> Path:
    scene = json.loads(Path(scene_path).read_text())
    s = Scene(scene, size)
    Image.fromarray(s.frame(int(at * s.fps))).save(out)
    return out
