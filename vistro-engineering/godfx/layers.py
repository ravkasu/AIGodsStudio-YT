"""Procedural VFX layers. Every motion is periodic over the clip, so videos loop seamlessly.

Each layer is built once (precomputation) and then asked for frame contributions with
`render(phase)` where phase runs 0..1 over the whole clip. It returns a list of
(resolution, array) pairs: "low" is 1/4 of the output size, "half" is 1/2.
Arrays are additive light (HxWx3 float32), except the "base" layer.
Positions in specs are fractions of the frame (x of width, y of height).
Sizes are fractions of the frame width.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from .util import TAU, band, blur, catmull_rom, resize, rgb, sample, tileable_fbm


class Ctx:
    def __init__(self, W: int, H: int, seed: int = 7):
        self.W, self.H, self.seed = W, H, seed
        self.duration, self.fps = 18.0, 30
        self.res = {"low": (W // 4, H // 4), "half": (W // 2, H // 2), "full": (W, H)}
        self._grids: dict = {}
        self._tex: dict = {}

    def grid(self, key: str):
        """(u, v) coordinates in units of frame width for the given resolution."""
        if key not in self._grids:
            w, h = self.res[key]
            v, u = np.mgrid[0:h, 0:w].astype(np.float32)
            self._grids[key] = (u / w, v / w)
        return self._grids[key]

    def tex(self, n: int, cells: int = 4) -> np.ndarray:
        k = (n, cells)
        if k not in self._tex:
            self._tex[k] = tileable_fbm(512, cells=cells, seed=self.seed * 31 + n)
        return self._tex[k]

    def pos(self, key: str, xy) -> tuple[float, float]:
        """Frame fraction -> (u, v) grid units."""
        w, h = self.res[key]
        return float(xy[0]), float(xy[1]) * h / w


class Layer:
    group = "back"  # back (behind the god), front (in front), after (over the water reflection)

    def __init__(self, spec: dict, ctx: Ctx):
        self.spec, self.ctx = spec, ctx
        self.group = spec.get("group", self.group)
        self.opacity = float(spec.get("opacity", 1.0))

    def render(self, phase: float):
        raise NotImplementedError

    def factor(self, sec: float) -> float:
        """Brightness multiplier over time: optional fade-in and event flashes."""
        k = 1.0
        if "fade_in" in self.spec:
            a, b = self.spec["fade_in"]
            k *= float(np.clip((sec - a) / max(b - a, 1e-3), 0, 1))
        ev = self.spec.get("events")
        if ev:
            k *= float(ev.get("base", 1.0)) + float(ev.get("gain", 2.0)) * envelope(
                sec, ev["times"], float(ev.get("decay", 0.3)), bool(ev.get("flicker", True)))
        return k


def envelope(sec: float, times, decay: float = 0.3, flicker: bool = True) -> float:
    """Sum of sharp-attack, exponential-decay pulses (lightning-style flicker optional)."""
    e = 0.0
    for t0 in times:
        dt = sec - float(t0)
        if dt < 0 or dt > decay * 8:
            continue
        v = float(np.exp(-dt / decay))
        if flicker:
            v *= 1.0 if dt < 0.06 else 0.35 if dt < 0.1 else 0.95 if dt < 0.17 else 0.6
        e += v
    return e


class Gradient(Layer):
    """Background sky: vertical gradient plus an optional soft glow."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        w, h = ctx.res["low"]
        u, v = ctx.grid("low")
        top, bottom = rgb(spec.get("top", "#05030a")), rgb(spec.get("bottom", "#000000"))
        t = (v / v.max())[..., None]
        img = top * (1 - t) + bottom * t
        if "glow" in spec:
            g = spec["glow"]
            cx, cy = ctx.pos("low", g["at"])
            r = float(g.get("radius", 0.5))
            d2 = ((u - cx) ** 2 + (v - cy) ** 2) / (r * r)
            img = img + rgb(g["color"]) * np.exp(-d2)[..., None] * float(g.get("strength", 1))
        self.img = img.astype(np.float32)

    def render(self, phase):
        return [("low", self.img)]


class Stars(Layer):
    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        rng = np.random.default_rng(ctx.seed + 101)
        n = int(spec.get("count", 400))
        w, h = ctx.res["half"]
        y_max = float(spec.get("below", 0.75))
        self.x = rng.integers(0, w, n)
        self.y = rng.integers(0, int(h * y_max), n)
        self.b = rng.random(n).astype(np.float32) ** 3 * 1.4 + 0.05
        self.k = rng.integers(1, 5, n)
        self.p = rng.random(n)
        self.color = rgb(spec.get("color", "#cfe0ff"))
        self.shape = (h, w)

    def render(self, phase):
        tw = 0.55 + 0.45 * np.sin(TAU * (self.k * phase + self.p))
        buf = np.zeros(self.shape, np.float32)
        np.add.at(buf, (self.y, self.x), self.b * tw * self.opacity)
        buf = np.maximum(buf, 0.6 * (np.roll(buf, 1, 0) + np.roll(buf, 1, 1)) * 0.5)
        return [("half", buf[..., None] * self.color)]


class Smoke(Layer):
    """Drifting, curling fractal smoke / clouds / mist."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        u, v = ctx.grid("low")
        self.color = rgb(spec.get("color", "#802020"))
        self.color2 = rgb(spec.get("color2", spec.get("color", "#802020")))
        self.scale = 512 * float(spec.get("scale", 1.0))  # texture px per frame width
        self.flow = np.asarray(spec.get("flow", [1, 0]), np.float32)  # loops per clip (ints)
        self.warp = float(spec.get("warp", 60))
        self.threshold = float(spec.get("threshold", 0.35))
        self.gamma = float(spec.get("gamma", 1.6))
        self.texA = ctx.tex(int(spec.get("seed", 1)), cells=int(spec.get("cells", 3)))
        self.texB = ctx.tex(int(spec.get("seed", 1)) + 50, cells=3)
        self.U, self.V = u * self.scale, v * self.scale
        mask = np.ones_like(u)
        if "band" in spec:
            b = spec["band"]
            vh = v / v.max()
            mask *= band(vh, b[0], b[1], b[2] if len(b) > 2 else 0.1)
        if "around" in spec:
            a = spec["around"]
            cx, cy = ctx.pos("low", a["at"])
            r = float(a.get("radius", 0.4))
            mask *= np.exp(-((u - cx) ** 2 + (v - cy) ** 2) / (r * r))
        # colour varies across the smoke for depth
        self.mix = ctx.tex(int(spec.get("seed", 1)) + 99, cells=2)
        self.mask = mask.astype(np.float32)

    def render(self, phase):
        s = 512
        fx, fy = self.flow * s * phase
        w = sample(self.texB, self.V * 0.7 - fy * 0.5, self.U * 0.7 + fx * 0.5) - 0.5
        n = sample(self.texA, self.V + fy + w * self.warp, self.U + fx + w * self.warp)
        d = np.clip((n - self.threshold) / (1 - self.threshold), 0, 1) ** self.gamma
        d *= self.mask * self.opacity
        m = sample(self.mix, self.V * 0.5, self.U * 0.5)[..., None]
        col = self.color * (1 - m) + self.color2 * m
        return [("low", d[..., None] * col)]


class Stream(Layer):
    """A flowing ribbon of energy / water / smoke along a curve (Ganga, a serpent, a fire tail)."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.color = rgb(spec.get("color", "#30e0ff"))
        self.core = rgb(spec.get("core", "#e8ffff"))
        pts = catmull_rom(spec["points"], 32)
        w0, w1 = spec.get("width", [0.03, 0.08])
        masks = {}
        for key in ("low", "half"):
            w, h = ctx.res[key]
            ss = 2
            im = Image.new("L", (w * ss, h * ss), 0)
            dr = ImageDraw.Draw(im)
            n = len(pts)
            for i in range(n - 1):
                t = i / (n - 1)
                width = (w0 + (w1 - w0) * t) * w * ss
                a = (pts[i][0] * w * ss, pts[i][1] * h * ss)
                b = (pts[i + 1][0] * w * ss, pts[i + 1][1] * h * ss)
                dr.line([a, b], fill=255, width=max(1, int(width)))
                r = width / 2
                dr.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=255)
            m = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
            masks[key] = m
        wl, _ = ctx.res["low"]
        self.soft = blur(masks["low"], wl * w1 * 0.6) * 1.2
        self.body = blur(masks["low"], 1.5)
        wh, _ = ctx.res["half"]
        thin = blur(masks["half"], 2.0)
        self.core_mask = np.clip((thin - 0.55) / 0.45, 0, 1) ** 1.5
        u, v = ctx.grid("low")
        uh, vh = ctx.grid("half")
        sc = 512 * float(spec.get("scale", 2.0))
        self.U, self.V, self.Uh, self.Vh = u * sc, v * sc, uh * sc, vh * sc
        self.flow = np.asarray(spec.get("flow", [0, -2]), np.float32)
        self.tex = ctx.tex(int(spec.get("seed", 3)), cells=4)
        self.tex2 = ctx.tex(int(spec.get("seed", 3)) + 7, cells=6)
        self.pulse = spec.get("pulse", {"loops": 2, "amount": 0.15})

    def render(self, phase):
        fx, fy = self.flow * 512 * phase
        n = sample(self.tex, self.V + fy, self.U + fx)
        n2 = sample(self.tex2, self.V * 1.3 + fy * 1.5, self.U * 1.3 - fx)
        p = 1 + self.pulse.get("amount", 0.15) * np.sin(TAU * self.pulse.get("loops", 2) * phase)
        streaks = np.clip(n * 1.1 + n2 * 0.7 - 0.75, 0, 1.2) ** 1.3
        low = (self.soft[..., None] * self.color * 0.4
               + (self.body * (0.25 + streaks))[..., None] * self.color * 0.85) * p
        nh = sample(self.tex2, self.Vh * 1.3 + fy * 1.5, self.Uh * 1.3 - fx)
        half = (self.core_mask * np.clip(nh * 1.6 - 0.75, 0, 1.0))[..., None] * self.core * (0.6 * p)
        return [("low", low * self.opacity), ("half", half * self.opacity)]


class Particles(Layer):
    """Embers, snow, sparks, petals: soft points drifting in a loop."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        rng = np.random.default_rng(ctx.seed + int(spec.get("seed", 11)))
        n = int(spec.get("count", 200))
        self.x0 = rng.random(n)
        self.y0 = rng.random(n)
        vy = int(spec.get("rise", -1))  # loops per clip: negative rises, positive falls
        self.vy = np.where(rng.random(n) < 0.5, vy, vy * 2) if vy else np.zeros(n)
        self.vx = int(spec.get("drift", 0))
        self.sway = float(spec.get("sway", 0.02))
        self.sk = rng.integers(1, 4, n)
        self.sp = rng.random(n)
        self.size = (rng.random(n) ** 2 * 0.8 + 0.4) * float(spec.get("size", 3))
        self.bright = (rng.random(n) * 0.7 + 0.3) * float(spec.get("brightness", 1.2))
        self.tk = rng.integers(1, 6, n)
        self.color = rgb(spec.get("color", "#ffa040"))
        self.region = spec.get("band", [0, 1])
        w, h = ctx.res["half"]
        self.w, self.h = w, h
        self.sprites = {}

    def sprite(self, r: float) -> np.ndarray:
        k = round(r * 2) / 2
        if k not in self.sprites:
            R = int(np.ceil(k * 3)) + 1
            yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
            core = np.exp(-(xx ** 2 + yy ** 2) / (2 * max(k, 0.5) ** 2))
            halo = 0.25 * np.exp(-(xx ** 2 + yy ** 2) / (2 * (max(k, 0.5) * 2.5) ** 2))
            self.sprites[k] = (core + halo).astype(np.float32)
        return self.sprites[k]

    def render(self, phase):
        w, h = self.w, self.h
        y0, y1 = self.region[0], self.region[1]
        yf = (self.y0 + self.vy * phase) % 1.0
        y = (y0 + yf * (y1 - y0)) * h
        x = ((self.x0 + self.vx * phase + self.sway * np.sin(TAU * (self.sk * phase + self.sp))) % 1.0) * w
        tw = 0.6 + 0.4 * np.sin(TAU * (self.tk * phase + self.sp))
        # fade in/out at the edges of the band so particles never pop
        edge = np.clip(np.minimum(yf, 1 - yf) * 8, 0, 1)
        b = self.bright * tw * edge * self.opacity
        buf = np.zeros((h, w), np.float32)
        for xi, yi, si, bi in zip(x, y, self.size, b):
            if bi <= 0.01:
                continue
            s = self.sprite(si / 2)
            R = s.shape[0] // 2
            xi, yi = int(xi), int(yi)
            ya, yb, xa, xb = yi - R, yi + R + 1, xi - R, xi + R + 1
            if ya < 0 or xa < 0 or yb > h or xb > w:
                continue
            buf[ya:yb, xa:xb] += s * bi
        return [("half", buf[..., None] * self.color)]


class Rays(Layer):
    """God rays / an aura ring from a point, slowly turning."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        u, v = ctx.grid("low")
        cx, cy = ctx.pos("low", spec.get("at", [0.5, 0.4]))
        dx, dy = u - cx, v - cy
        self.r = np.sqrt(dx * dx + dy * dy)
        self.theta = np.arctan2(dy, dx)
        self.color = rgb(spec.get("color", "#ffd890"))
        L = float(spec.get("length", 0.6))
        ring = spec.get("ring")
        if ring:
            R, th = float(ring[0]), float(ring[1])
            self.fall = np.exp(-((self.r - R) / th) ** 2) + 0.35 * np.exp(-self.r / R) * (self.r < R)
        else:
            self.fall = np.exp(-self.r / L) * (1 - np.exp(-self.r / 0.02))
        rng = np.random.default_rng(ctx.seed + 5)
        m = int(spec.get("count", 7))
        self.k = rng.integers(3, 16, m)
        self.ph = rng.random(m) * TAU
        self.spin = rng.choice([-1, 1], m) * rng.integers(1, 3, m)
        self.fall = self.fall.astype(np.float32)

    def render(self, phase):
        pat = np.zeros_like(self.theta)
        for k, ph, sp in zip(self.k, self.ph, self.spin):
            # rotating k-fold pattern; sp/k turns per clip keeps it loopable
            pat += 0.5 + 0.5 * np.cos(k * self.theta + ph + TAU * sp * phase)
        pat = (pat / len(self.k)) ** float(self.spec.get("sharpness", 3)) * 2.2
        return [("low", (self.fall * pat * self.opacity)[..., None] * self.color)]


class Flare(Layer):
    """A pulsing point of light with star streaks (third eye, weapon tip, jewel)."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        u, v = ctx.grid("half")
        cx, cy = ctx.pos("half", spec["at"])
        s = float(spec.get("size", 0.02))
        dx, dy = u - cx, v - cy
        r2 = dx * dx + dy * dy
        core = np.exp(-r2 / (2 * (s * 0.25) ** 2)) * 3
        halo = np.exp(-r2 / (2 * (s * 1.6) ** 2)) * 0.6
        L = float(spec.get("streak", 0.12))
        hs = np.exp(-(dx / L) ** 2 - (dy / (s * 0.08)) ** 2) * 0.9
        vs = np.exp(-(dy / (L * 0.6)) ** 2 - (dx / (s * 0.08)) ** 2) * 0.6
        dd = (dx + dy) / np.sqrt(2)
        de = (dx - dy) / np.sqrt(2)
        diag = (np.exp(-(dd / (L * 0.35)) ** 2 - (de / (s * 0.06)) ** 2)
                + np.exp(-(de / (L * 0.35)) ** 2 - (dd / (s * 0.06)) ** 2)) * 0.35
        self.img = ((core + halo + hs + vs + diag)[..., None] * rgb(spec.get("color", "#fff2d0"))).astype(np.float32)
        p = spec.get("pulse", {})
        self.loops, self.amount = int(p.get("loops", 3)), float(p.get("amount", 0.35))
        self.offset = float(p.get("offset", 0))

    def render(self, phase):
        k = 1 + self.amount * np.sin(TAU * (self.loops * phase + self.offset))
        return [("half", self.img * (k * self.opacity))]


KINDS = {
    "gradient": Gradient,
    "stars": Stars,
    "smoke": Smoke,
    "stream": Stream,
    "particles": Particles,
    "rays": Rays,
    "flare": Flare,
}


def build(spec: dict, ctx: Ctx) -> Layer:
    from . import fx2  # registers the extra layer types
    KINDS.update(fx2.KINDS)
    kind = spec["type"]
    if kind not in KINDS:
        raise ValueError(f"unknown layer type {kind!r}; known: {', '.join(KINDS)}")
    return KINDS[kind](spec, ctx)


def upscale(arr: np.ndarray, w: int, h: int) -> np.ndarray:
    return resize(arr, w, h, Image.BILINEAR)
