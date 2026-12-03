"""Signature effects: particle-light bodies, rings of fire, cosmic vortex, shockwaves,
lightning and rain. Timed layers (timed = True) get render_t(phase, seconds)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from .layers import Ctx, Layer, envelope
from .util import TAU, blur, resize, rgb, sample, soft_blur

FIRE = [(0.0, "#000000"), (0.18, "#5a0800"), (0.38, "#c22a00"), (0.6, "#ff7a10"),
        (0.8, "#ffc040"), (1.0, "#fff4c8"), (1.6, "#ffffff")]


def palette(v: np.ndarray, stops=FIRE) -> np.ndarray:
    xs = [s[0] for s in stops]
    cols = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(v, xs, cols[:, c]) for c in range(3)], axis=-1).astype(np.float32)


def _polar(ctx: Ctx, key: str, at, extent: float):
    """Polar coords inside the bounding box around `at` (extent in frame widths)."""
    w, h = ctx.res[key]
    cx, cy = ctx.pos(key, at)
    x0, x1 = max(0, int((cx - extent) * w)), min(w, int((cx + extent) * w) + 1)
    y0, y1 = max(0, int((cy - extent) * w)), min(h, int((cy + extent) * w) + 1)
    v, u = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u, v = u / w - cx, v / w - cy
    return (y0, y1, x0, x1), np.sqrt(u * u + v * v), np.arctan2(v, u)


class FireRing(Layer):
    """Prabhamandala: a ring of living flames (Nataraja's cosmic fire)."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.R = float(spec.get("radius", 0.4))
        self.th = float(spec.get("thickness", 0.012))
        self.fh = float(spec.get("flame", 0.07))
        ext = self.R + self.fh * 1.6
        self.key = "half"
        self.box, self.r, self.t = _polar(ctx, self.key, spec.get("at", [0.5, 0.5]), ext)
        self.tongues = int(spec.get("tongues", 36))
        self.tex = ctx.tex(int(spec.get("seed", 21)), cells=6)
        self.tex2 = ctx.tex(int(spec.get("seed", 21)) + 3, cells=10)
        self.loops = int(spec.get("loops", 6))
        self.spin = int(spec.get("spin", 1))
        self.gain = float(spec.get("intensity", 1.0))
        self.X = (self.t / TAU) * 512 * 6
        self.Y = self.r * 512 * 5

    def render(self, phase):
        w, h = self.ctx.res[self.key]
        shift = self.spin * 512 * 6 * phase / 6  # one full turn of the texture every 6/spin clips
        n = sample(self.tex, self.Y - self.loops * 512 * phase, self.X + shift)
        n2 = sample(self.tex2, self.Y * 1.7 - self.loops * 512 * phase * 1.5, self.X * 1.5 - shift)
        shape = 0.5 + 0.5 * np.cos(self.tongues * self.t + 3 * n - TAU * 2 * phase)
        hl = self.fh * (0.3 + 0.7 * shape ** 1.5) * (0.55 + 0.9 * n)
        d = self.r - self.R
        flames = np.clip(1 - np.maximum(d, 0) / np.maximum(hl, 1e-4), 0, 1) ** 1.4 * (d > -self.th * 2)
        inner = np.clip(1 + d / (self.fh * 0.35 * (0.5 + n2)), 0, 1) * (d <= 0)
        core = np.exp(-(d / self.th) ** 2) * 0.55
        v = (flames * (0.3 + 0.6 * n2) + inner * 0.3 * n2 + core) * self.gain * self.opacity
        out = np.zeros((h, w, 3), np.float32)
        y0, y1, x0, x1 = self.box
        out[y0:y1, x0:x1] = palette(v)
        return [(self.key, out)]


class Vortex(Layer):
    """A slowly turning spiral galaxy / cosmic whirlpool."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        self.Rm = float(spec.get("radius", 0.7))
        self.box, self.r, self.t = _polar(ctx, "low", spec.get("at", [0.5, 0.5]), self.Rm * 1.2)
        self.arms = int(spec.get("arms", 2))
        self.twist = float(spec.get("twist", 6))
        self.tex = ctx.tex(int(spec.get("seed", 31)), cells=4)
        self.c1, self.c2 = rgb(spec.get("color", "#3a1a80")), rgb(spec.get("color2", "#ff9040"))
        self.spin = int(spec.get("spin", 1))
        lr = np.log(self.r + 0.02)
        self.base = self.t * self.arms + self.twist * lr
        self.fall = np.exp(-(self.r / self.Rm) ** 2) * (1 - np.exp(-(self.r / 0.03) ** 2))
        self.core = np.exp(-(self.r / (self.Rm * 0.12)) ** 2)

    def render(self, phase):
        w, h = self.ctx.res["low"]
        ang = self.base - TAU * self.spin * phase * self.arms
        arm = 0.5 + 0.5 * np.cos(ang)
        n = sample(self.tex, self.r * 900 - 512 * phase, (self.t / TAU) * 512 * 2 + 512 * self.spin * phase * 2)
        dens = (arm ** 2.2 * (0.4 + 0.9 * n)) * self.fall
        col = self.c1 * dens[..., None] + self.c2 * (self.core * (0.6 + 0.4 * n))[..., None]
        out = np.zeros((h, w, 3), np.float32)
        y0, y1, x0, x1 = self.box
        out[y0:y1, x0:x1] = col * self.opacity
        return [("low", out)]


class Shockwave(Layer):
    """Expanding rings of light (damaru beats, a divine footfall)."""
    timed = True

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        u, v = ctx.grid("low")
        cx, cy = ctx.pos("low", spec.get("at", [0.5, 0.5]))
        self.r = np.sqrt((u - cx) ** 2 + (v - cy) ** 2)
        self.times = spec.get("times", [])
        self.speed = float(spec.get("speed", 0.5))  # frame widths per second
        self.life = float(spec.get("life", 1.6))
        self.width = float(spec.get("width", 0.02))
        self.color = rgb(spec.get("color", "#ffd080"))

    def render(self, phase):
        return []

    def render_t(self, phase, sec):
        acc = None
        for t0 in self.times:
            dt = sec - float(t0)
            if not 0 <= dt <= self.life:
                continue
            R = self.speed * dt
            fade = (1 - dt / self.life) ** 1.5
            ring = np.exp(-((self.r - R) / (self.width * (1 + dt))) ** 2) * fade
            acc = ring if acc is None else acc + ring
        if acc is None:
            return []
        return [("low", (acc * self.opacity)[..., None] * self.color)]


class Figure(Layer):
    """A god formed from thousands of points of light, assembling out of cosmic dust."""
    timed = True

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        from .art import svg_to_image
        from .render import ROOT

        W, H = ctx.W, ctx.H
        hw, hh = ctx.res["half"]
        ph = int(float(spec.get("height", 0.6)) * hh)
        im = svg_to_image(ROOT / spec["svg"], ph)
        arr = np.asarray(im, np.float32) / 255
        a = arr[..., :3].mean(axis=-1) * arr[..., 3]  # dark lines in the SVG become engraved detail
        pad = 8
        a = np.pad(a, pad)
        edge = np.abs(a - blur(a, 1.6)) * 4
        edge = np.clip(edge, 0, 1)
        w_ = a * 0.2 + edge * float(spec.get("edge_boost", 3.0))
        p = (w_ / w_.sum()).ravel()
        rng = np.random.default_rng(ctx.seed + 77)
        scale = (W * H) / (2160 * 3840)
        n = int(float(spec.get("count", 60000)) * max(scale, 0.12))
        idx = rng.choice(p.size, n, p=p)
        py, px = np.divmod(idx, a.shape[1])
        jitter = rng.random((2, n)) - 0.5
        ox = float(spec.get("x", 0.5)) * hw - a.shape[1] / 2
        oy = float(spec.get("y", 0.88)) * hh - a.shape[0] + pad
        self.tx = (px + jitter[0] + ox).astype(np.float32)
        self.ty = (py + jitter[1] + oy).astype(np.float32)
        self.isedge = edge.ravel()[idx] > 0.35
        self.b = (0.35 + rng.random(n) * 0.65).astype(np.float32) * float(spec.get("brightness", 1.0))
        self.b *= np.where(self.isedge, 1.6, 0.8)
        # start: a swirling disc of dust
        cx, cy = float(spec.get("from", [0.5, 0.5])[0]) * hw, float(spec.get("from", [0.5, 0.5])[1]) * hh
        ang = rng.random(n) * TAU
        rad = (0.25 + rng.random(n) * 0.75) * hw * 0.75
        self.sx = (cx + np.cos(ang) * rad).astype(np.float32)
        self.sy = (cy + np.sin(ang) * rad * 1.2).astype(np.float32)
        self.cx, self.cy = cx, cy
        self.delay = rng.random(n).astype(np.float32) * 0.45
        self.tk = rng.integers(1, 5, n)
        self.tp = rng.random(n).astype(np.float32)
        self.assemble = spec.get("assemble", [0.3, 3.5])
        self.c_in = rgb(spec.get("color", "#ffb040"))
        self.c_edge = rgb(spec.get("edge_color", "#fff0c0"))
        self.shimmer = float(spec.get("shimmer", 0.6))
        # faint solid body so the form reads clearly
        fill = np.zeros((hh, hw), np.float32)
        y0, x0 = int(round(oy)), int(round(ox))
        ys, xs = max(0, y0), max(0, x0)
        ye, xe = min(hh, y0 + a.shape[0]), min(hw, x0 + a.shape[1])
        fill[ys:ye, xs:xe] = a[ys - y0:ye - y0, xs - x0:xe - x0]
        self.fill = blur(fill, 1.5)[..., None] * rgb(spec.get("fill", "#40180a")) * float(spec.get("fill_opacity", 0.6))
        self.hw, self.hh = hw, hh

    def render(self, phase):
        return []

    def render_t(self, phase, sec):
        a0, a1 = self.assemble
        span = max(a1 - a0, 1e-3)
        e = np.clip((sec - a0) / span * 1.45 - self.delay, 0, 1)
        e = 1 - (1 - e) ** 3  # ease out
        swirl = (1 - e) * 2.4
        dx, dy = self.sx - self.cx, self.sy - self.cy
        c, s = np.cos(swirl), np.sin(swirl)
        sx = self.cx + dx * c - dy * s
        sy = self.cy + dx * s + dy * c
        sh = self.shimmer
        x = sx + (self.tx - sx) * e + sh * np.sin(TAU * (self.tk * phase + self.tp))
        y = sy + (self.ty - sy) * e + sh * np.cos(TAU * (self.tk * phase + self.tp * 1.3))
        tw = 0.7 + 0.3 * np.sin(TAU * (self.tk * 2 * phase + self.tp))
        b = self.b * tw * (0.35 + 0.65 * e)
        xi, yi = x.astype(np.int64), y.astype(np.int64)
        ok = (xi >= 0) & (yi >= 0) & (xi < self.hw) & (yi < self.hh)
        bufe = np.zeros((self.hh, self.hw), np.float32)
        bufi = np.zeros((self.hh, self.hw), np.float32)
        m = ok & self.isedge
        np.add.at(bufe, (yi[m], xi[m]), b[m])
        m = ok & ~self.isedge
        np.add.at(bufi, (yi[m], xi[m]), b[m])
        glow = soft_blur(bufe + bufi * 0.6, 6) * float(self.spec.get("glow", 2.0))
        img = bufe[..., None] * self.c_edge + bufi[..., None] * self.c_in + glow[..., None] * self.c_in
        settled = float(np.clip((sec - a0) / span, 0, 1)) ** 2
        img += self.fill * settled
        return [("half", img * self.opacity)]


class Lightning(Layer):
    """Branching lightning bolts at given times (strike a trishul, split the sky)."""
    timed = True

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        hw, hh = ctx.res["half"]
        self.color = rgb(spec.get("color", "#cfe0ff"))
        self.glow_c = rgb(spec.get("glow", "#6a80ff"))
        self.decay = float(spec.get("decay", 0.25))
        self.strikes = []
        rng = np.random.default_rng(ctx.seed + 404)
        for st in spec["strikes"]:
            im = Image.new("L", (hw * 2, hh * 2), 0)
            dr = ImageDraw.Draw(im)
            a = np.array([st["from"][0] * hw * 2, st["from"][1] * hh * 2])
            b = np.array([st["to"][0] * hw * 2, st["to"][1] * hh * 2])
            width = float(st.get("width", spec.get("width", 0.006))) * hw * 2
            self._bolt(dr, rng, a, b, width, depth=0, branches=int(st.get("branches", 4)))
            m = np.asarray(im.resize((hw, hh), Image.BOX), np.float32) / 255
            glow = blur(m, hw * 0.012) * 6 + blur(m, hw * 0.05) * 10
            self.strikes.append((float(st["t"]), m, glow.astype(np.float32)))

    def _bolt(self, dr, rng, a, b, width, depth, branches):
        pts = [a, b]
        disp = np.linalg.norm(b - a) * 0.18
        for _ in range(7):
            new = [pts[0]]
            for p, q in zip(pts[:-1], pts[1:]):
                mid = (p + q) / 2
                d = q - p
                nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
                new += [mid + nrm * rng.normal(0, disp), q]
            pts = new
            disp *= 0.55
        n = len(pts)
        for i in range(n - 1):
            wdt = max(1, int(width * (1 - 0.6 * i / n)))
            dr.line([tuple(pts[i]), tuple(pts[i + 1])], fill=255, width=wdt)
        if depth < 2:
            for _ in range(branches if depth == 0 else 1):
                i = rng.integers(n // 6, n * 2 // 3)
                p = pts[i]
                d = (b - a) * rng.uniform(0.15, 0.35)
                ang = rng.uniform(-0.9, 0.9)
                c, s = np.cos(ang), np.sin(ang)
                q = p + np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
                self._bolt(dr, rng, p, q, width * 0.45, depth + 1, 1)

    def render(self, phase):
        return []

    def render_t(self, phase, sec):
        acc = None
        for t0, m, g in self.strikes:
            e = envelope(sec, [t0], self.decay, True)
            if e < 1e-3:
                continue
            img = m[..., None] * self.color * (3 * e) + g[..., None] * self.glow_c * (0.25 * e)
            acc = img if acc is None else acc + img
        return [] if acc is None else [("half", acc * self.opacity)]


class Rain(Layer):
    """Fast slanted rain streaks, looping."""

    def __init__(self, spec, ctx):
        super().__init__(spec, ctx)
        rng = np.random.default_rng(ctx.seed + 909)
        n = int(spec.get("count", 500))
        self.x0, self.y0 = rng.random(n), rng.random(n)
        self.k = rng.integers(int(spec.get("speed", 10)), int(spec.get("speed", 10)) + 5, n)
        self.len = (0.6 + rng.random(n) * 0.8) * float(spec.get("length", 0.035))
        self.b = (0.3 + rng.random(n) * 0.7)
        self.slant = float(spec.get("slant", 0.25))
        self.color = rgb(spec.get("color", "#9fb4d0"))
        self.width = int(spec.get("width", 1))

    def render(self, phase):
        w, h = self.ctx.res["half"]
        im = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(im)
        y = ((self.y0 + self.k * phase) % 1.0) * h * 1.1 - h * 0.05
        x = ((self.x0 + self.slant * self.k * phase * h / w) % 1.0) * w
        L = self.len * h
        for xi, yi, li, bi in zip(x, y, L, self.b):
            dr.line([(xi, yi), (xi - self.slant * li, yi - li)], fill=int(120 * bi), width=self.width)
        a = np.asarray(im, np.float32) / 255
        return [("half", (a * self.opacity)[..., None] * self.color)]


KINDS = {"firering": FireRing, "vortex": Vortex, "shockwave": Shockwave, "figure": Figure,
         "lightning": Lightning, "rain": Rain}
