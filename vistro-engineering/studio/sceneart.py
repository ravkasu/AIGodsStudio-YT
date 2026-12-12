#!/usr/bin/env python3
"""Code-painted 9:16 scene art for story Shorts (no AI credits, nothing to license).

  python3 sceneart.py prahlada OUT_DIR [--w 1350]

Draws rim-lit silhouettes over painted skies, god rays and palace pillars, then adds a
painterly texture and vignette. Writes shot1.jpg ... shotN.jpg. When AI paintings are
available, drop them into the same img/ folder with the same names to replace these.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SS = 2  # supersampling for shapes


class Canvas:
    def __init__(self, W: int, H: int, seed: int):
        self.W, self.H = W, H
        self.rng = np.random.default_rng(seed)
        self.img = np.zeros((H, W, 3), np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.x, self.y = xx / W, yy / H

    # ---- backgrounds -------------------------------------------------------------
    def gradient(self, stops):
        """stops: [(pos 0..1 top->bottom, (r,g,b)), ...]"""
        ps = [p for p, _ in stops]
        for c in range(3):
            self.img[..., c] = np.interp(self.y, ps, [col[c] / 255 for _, col in stops])

    def glow(self, cx, cy, radius, color, strength=1.0, aspect=1.0):
        d = np.sqrt(((self.x - cx) * aspect) ** 2 + ((self.y - cy) * self.H / self.W) ** 2)
        g = np.exp(-(d / radius) ** 2) * strength
        self.add(g, color)

    def rays(self, cx, cy, color, n=26, strength=0.35, spread=1.0, seed=0):
        r = np.random.default_rng(seed)
        ang = np.arctan2((self.y - cy) * self.H / self.W, self.x - cx)
        d = np.sqrt((self.x - cx) ** 2 + ((self.y - cy) * self.H / self.W) ** 2)
        m = np.zeros_like(ang)
        for k in range(n):
            a0 = r.uniform(-math.pi, math.pi) * spread
            w = r.uniform(0.01, 0.05)
            m += np.exp(-((np.angle(np.exp(1j * (ang - a0)))) / w) ** 2) * r.uniform(0.4, 1)
        m = np.clip(m, 0, 1.2) * np.exp(-d * 1.4) * strength
        self.add(m, color)

    def add(self, mask, color, mode="screen"):
        col = np.array(color, np.float32) / 255
        if mode == "screen":
            self.img = 1 - (1 - self.img) * (1 - mask[..., None] * col)
        else:
            self.img = self.img * (1 - mask[..., None]) + mask[..., None] * col

    # ---- shapes ------------------------------------------------------------------
    def mask(self, draw_fn) -> np.ndarray:
        im = Image.new("L", (self.W * SS, self.H * SS), 0)
        d = ImageDraw.Draw(im)
        S = lambda pts: [(x * self.W * SS, y * self.H * SS) for x, y in pts]  # noqa: E731
        draw_fn(d, S, self.W * SS, self.H * SS)
        im = im.resize((self.W, self.H), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255

    def silhouette(self, m, fill, rim, light=(0.5, 0.2), glow_r=0.03, glow=0.9, rim_w=0.006):
        """Paint a dark figure with a soft glow behind it and a rim of light on the lit edge."""
        mi = Image.fromarray((m * 255).astype(np.uint8))
        g = np.asarray(mi.filter(ImageFilter.GaussianBlur(self.W * glow_r)), np.float32) / 255
        self.add(np.clip(g * glow, 0, 1), rim)
        # body with subtle vertical shading
        shade = (0.75 + 0.5 * (1 - self.y))[..., None]
        body = np.array(fill, np.float32)[None, None] / 255 * shade
        self.img = self.img * (1 - m[..., None]) + body * m[..., None]
        # rim: edge facing the light
        lx, ly = light
        cy0, cx0 = np.average(self.y, weights=m + 1e-6), np.average(self.x, weights=m + 1e-6)
        vx, vy = lx - cx0, ly - cy0
        n = math.hypot(vx, vy) or 1
        dx, dy = -vx / n * self.W * rim_w, -vy / n * self.W * rim_w
        sh = np.asarray(ImageChops.offset(mi, int(round(dx)), int(round(dy))), np.float32) / 255
        rr = np.clip(m - sh, 0, 1)
        rr = np.asarray(Image.fromarray((rr * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(1.2)), np.float32) / 255
        self.add(np.clip(rr * 1.3, 0, 1), rim, mode="over")

    def paint_mask(self, m, color, mode="screen"):
        self.add(m, color, mode)

    # ---- finish ------------------------------------------------------------------
    def finish(self, path: Path, vignette=0.55, grain=0.05):
        H, W = self.H, self.W
        # painterly texture: streaky blurred noise in two directions
        n = self.rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
        ni = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        a = np.asarray(ni.filter(ImageFilter.BoxBlur(3)), np.float32) / 255 - 0.5
        tex = 1 + a[..., None] * grain * 4
        img = self.img * tex
        d = np.sqrt((self.x - 0.5) ** 2 + ((self.y - 0.5) * 0.8) ** 2)
        img *= (1 - vignette * np.clip((d - 0.25) / 0.45, 0, 1) ** 1.6)[..., None]
        # gentle film curve and warm lift
        img = np.clip(img, 0, 1)
        img = img ** 0.95
        out = Image.fromarray((img * 255).astype(np.uint8))
        out = out.filter(ImageFilter.SMOOTH)
        out.save(path, quality=93)


# ---------------------------------------------------------------- figure library
def ell(d, S, cx, cy, rx, ry):
    (x0, y0), (x1, y1) = S([(cx - rx, cy - ry), (cx + rx, cy + ry)])
    d.ellipse([x0, y0, x1, y1], fill=255)


def poly(d, S, pts):
    d.polygon(S(pts), fill=255)


def line(d, S, pts, w):
    d.line(S(pts), fill=255, width=int(w), joint="curve")


def pillars(c: Canvas, xs, top, color_dark, rim, width=0.07, light=(0.5, 0.2)):
    def f(d, S, w, h):
        for x in xs:
            poly(d, S, [(x - width / 2, top), (x + width / 2, top), (x + width / 2, 1.0), (x - width / 2, 1.0)])
            poly(d, S, [(x - width * 0.75, top), (x + width * 0.75, top), (x + width * 0.62, top + 0.025),
                        (x - width * 0.62, top + 0.025)])
            for k in range(1, 6):  # carved bands
                yb = top + 0.09 * k
                poly(d, S, [(x - width * 0.6, yb), (x + width * 0.6, yb), (x + width * 0.6, yb + 0.012),
                            (x - width * 0.6, yb + 0.012)])
    m = c.mask(f)
    c.silhouette(m, color_dark, rim, light=light, glow_r=0.012, glow=0.35, rim_w=0.004)


def arch_band(c: Canvas, y, color_dark, rim, light=(0.5, 0.2)):
    def f(d, S, w, h):
        poly(d, S, [(0, 0), (1, 0), (1, y), (0, y)])
        for k in range(5):
            cx = 0.1 + 0.2 * k
            (x0, y0), (x1, y1) = S([(cx - 0.09, y - 0.06), (cx + 0.09, y + 0.06)])
            d.pieslice([x0, y0, x1, y1], 0, 180, fill=255)
    m = c.mask(f)
    c.silhouette(m, color_dark, rim, light=light, glow_r=0.01, glow=0.3)


def floor(c: Canvas, y, color):
    m = np.clip((c.y - y) / 0.25, 0, 1) ** 0.8
    c.add(m * 0.85, color, mode="over")


def crown(d, S, cx, top, w, h, n=5):
    pts = [(cx - w / 2, top + h)]
    for k in range(n):
        x = cx - w / 2 + w * (k + 0.5) / n
        pts += [(x - w / (2 * n) * 0.6, top + h * 0.45), (x, top), (x + w / (2 * n) * 0.6, top + h * 0.45)]
    pts += [(cx + w / 2, top + h)]
    poly(d, S, pts)


def king(cx, base, s, pose="raised", mace=False):
    """Standing crowned king. pose: raised (arms up in a V) | strike (right arm high with mace)."""
    def f(d, S, w, h):
        hy = base - 0.86 * s
        ell(d, S, cx, hy, 0.06 * s, 0.04 * s)                        # head
        crown(d, S, cx, hy - 0.09 * s, 0.1 * s, 0.065 * s)            # crown
        ell(d, S, cx, hy + 0.11 * s, 0.13 * s, 0.05 * s)            # shoulders
        poly(d, S, [(cx - 0.03 * s, hy + 0.025 * s), (cx + 0.03 * s, hy + 0.025 * s),
                    (cx + 0.035 * s, hy + 0.06 * s), (cx - 0.035 * s, hy + 0.06 * s)])  # neck
        poly(d, S, [(cx - 0.12 * s, hy + 0.07 * s), (cx + 0.12 * s, hy + 0.07 * s), (cx + 0.09 * s, base - 0.45 * s),
                    (cx - 0.09 * s, base - 0.45 * s)])                   # torso
        poly(d, S, [(cx - 0.1 * s, base - 0.47 * s), (cx + 0.1 * s, base - 0.47 * s), (cx + 0.16 * s, base),
                    (cx + 0.02 * s, base), (cx, base - 0.2 * s), (cx - 0.02 * s, base),
                    (cx - 0.16 * s, base)])                              # dhoti / legs
        poly(d, S, [(cx - 0.12 * s, hy + 0.07 * s), (cx - 0.22 * s, base - 0.02 * s), (cx - 0.12 * s, base - 0.05 * s)])
        poly(d, S, [(cx + 0.12 * s, hy + 0.07 * s), (cx + 0.22 * s, base - 0.02 * s), (cx + 0.12 * s, base - 0.05 * s)])
        aw = 0.05 * s * w
        sh_l, sh_r = (cx - 0.11 * s, hy + 0.09 * s), (cx + 0.11 * s, hy + 0.09 * s)
        if pose == "raised":
            line(d, S, [sh_l, (cx - 0.2 * s, hy - 0.02 * s), (cx - 0.25 * s, hy - 0.16 * s)], aw)
            line(d, S, [sh_r, (cx + 0.2 * s, hy - 0.02 * s), (cx + 0.25 * s, hy - 0.16 * s)], aw)
            ell(d, S, cx - 0.25 * s, hy - 0.17 * s, 0.025 * s, 0.016 * s)
            ell(d, S, cx + 0.25 * s, hy - 0.17 * s, 0.025 * s, 0.016 * s)
        else:
            line(d, S, [sh_l, (cx - 0.17 * s, hy + 0.2 * s), (cx - 0.12 * s, hy + 0.32 * s)], aw)
            line(d, S, [sh_r, (cx + 0.2 * s, hy - 0.02 * s), (cx + 0.3 * s, hy - 0.12 * s)], aw)
            if mace:
                line(d, S, [(cx + 0.28 * s, hy - 0.08 * s), (cx + 0.45 * s, hy - 0.22 * s)], 0.022 * s * w)
                ell(d, S, cx + 0.47 * s, hy - 0.24 * s, 0.05 * s, 0.03 * s)
    return f


def child(cx, base, s, kneel=False):
    """Little Prahlada seated cross-legged (or kneeling) with folded hands."""
    def f(d, S, w, h):
        hy = base - (0.36 if not kneel else 0.4) * s
        ell(d, S, cx, hy, 0.065 * s, 0.042 * s)                                   # head
        ell(d, S, cx, hy + 0.07 * s, 0.075 * s, 0.03 * s)                          # shoulders
        ell(d, S, cx, hy - 0.05 * s, 0.024 * s, 0.017 * s)                         # topknot
        poly(d, S, [(cx - 0.05 * s, hy + 0.03 * s), (cx + 0.05 * s, hy + 0.03 * s), (cx + 0.07 * s, base - 0.1 * s),
                    (cx - 0.07 * s, base - 0.1 * s)])                               # torso
        poly(d, S, [(cx - 0.012 * s, hy + 0.06 * s), (cx + 0.012 * s, hy + 0.06 * s), (cx + 0.02 * s, hy + 0.16 * s),
                    (cx - 0.02 * s, hy + 0.16 * s)])                                # folded hands
        line(d, S, [(cx - 0.05 * s, hy + 0.06 * s), (cx - 0.06 * s, hy + 0.15 * s), (cx - 0.015 * s, hy + 0.15 * s)],
             0.028 * s * w)
        line(d, S, [(cx + 0.05 * s, hy + 0.06 * s), (cx + 0.06 * s, hy + 0.15 * s), (cx + 0.015 * s, hy + 0.15 * s)],
             0.028 * s * w)
        if kneel:
            poly(d, S, [(cx - 0.08 * s, base - 0.12 * s), (cx + 0.08 * s, base - 0.12 * s), (cx + 0.12 * s, base),
                        (cx - 0.1 * s, base)])
        else:
            ell(d, S, cx, base - 0.06 * s, 0.16 * s, 0.065 * s)                    # crossed legs
    return f


def narasimha(cx, base, s, pose="burst"):
    """Lion-man with a flaming mane, crown, broad shoulders. burst: arms flung wide; bless: seated, hand raised."""
    def f(d, S, w, h):
        hy = base - (0.82 if pose == "burst" else 0.7) * s
        # mane: spiky radial shape
        pts = []
        for k in range(44):
            a = 2 * math.pi * k / 44
            r = (0.21 if k % 2 else 0.15) * s
            pts.append((cx + math.cos(a) * r, hy + 0.01 * s + math.sin(a) * r * 1.05 * w / h))
        poly(d, S, pts)
        crown(d, S, cx, hy - 0.17 * s, 0.13 * s, 0.08 * s, n=5)
        ell(d, S, cx, hy + 0.035 * s, 0.07 * s, 0.05 * s)                           # muzzle
        poly(d, S, [(cx - 0.2 * s, hy + 0.11 * s), (cx + 0.2 * s, hy + 0.11 * s), (cx + 0.14 * s, hy + 0.42 * s),
                    (cx - 0.14 * s, hy + 0.42 * s)])                                # chest
        aw = 0.065 * s * w
        if pose == "burst":
            poly(d, S, [(cx - 0.14 * s, hy + 0.4 * s), (cx + 0.14 * s, hy + 0.4 * s), (cx + 0.24 * s, base),
                        (cx - 0.24 * s, base)])
            for sg in (-1, 1):
                line(d, S, [(cx + sg * 0.18 * s, hy + 0.13 * s), (cx + sg * 0.33 * s, hy + 0.05 * s),
                            (cx + sg * 0.42 * s, hy - 0.12 * s)], aw)
                for k in range(4):  # claws
                    a = -math.pi / 2 + sg * (0.2 + 0.25 * k)
                    x0, y0 = cx + sg * 0.42 * s, hy - 0.12 * s
                    poly(d, S, [(x0 - 0.012 * s, y0), (x0 + 0.012 * s, y0),
                                (x0 + math.cos(a) * 0.07 * s, y0 + math.sin(a) * 0.07 * s)])
        else:
            poly(d, S, [(cx - 0.14 * s, hy + 0.4 * s), (cx + 0.14 * s, hy + 0.4 * s), (cx + 0.2 * s, base - 0.1 * s),
                        (cx - 0.2 * s, base - 0.1 * s)])                         # waist
            ell(d, S, cx, base - 0.08 * s, 0.32 * s, 0.07 * s)                         # seated lap
            line(d, S, [(cx + 0.18 * s, hy + 0.14 * s), (cx + 0.28 * s, hy + 0.3 * s), (cx + 0.27 * s, hy + 0.12 * s)], aw)
            poly(d, S, [(cx + 0.24 * s, hy + 0.12 * s), (cx + 0.31 * s, hy + 0.12 * s), (cx + 0.3 * s, hy + 0.02 * s),
                        (cx + 0.25 * s, hy + 0.02 * s)])                            # raised palm
            line(d, S, [(cx - 0.18 * s, hy + 0.14 * s), (cx - 0.26 * s, hy + 0.34 * s), (cx - 0.18 * s, hy + 0.48 * s)], aw)
    return f


def flames(c: Canvas, cx, cy, rx, ry, seed=3, n=60):
    r = np.random.default_rng(seed)
    for layer, col in enumerate([(255, 90, 20), (255, 160, 40), (255, 225, 120)]):
        def f(d, S, w, h, layer=layer):
            for k in range(n):
                a = r.uniform(0, 2 * math.pi)
                x, y = cx + math.cos(a) * rx * r.uniform(0.9, 1.1), cy + math.sin(a) * ry * r.uniform(0.9, 1.1)
                hh = r.uniform(0.05, 0.13) * (1 - layer * 0.28)
                ww = r.uniform(0.018, 0.035) * (1 - layer * 0.25)
                poly(d, S, [(x - ww, y), (x - ww * 0.5, y - hh * 0.5), (x + r.uniform(-0.02, 0.02), y - hh),
                            (x + ww * 0.5, y - hh * 0.5), (x + ww, y)])
        m = c.mask(f)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
        c.add(m * 0.95, col)


def burst_fragments(c: Canvas, cx, cy, seed=9, n=46):
    r = np.random.default_rng(seed)
    def f(d, S, w, h):
        for k in range(n):
            a = r.uniform(0, 2 * math.pi)
            dist = r.uniform(0.12, 0.5)
            x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.7
            sz = r.uniform(0.008, 0.03)
            pts = [(x + math.cos(a + t) * sz * r.uniform(0.6, 1.3), y + math.sin(a + t) * sz * r.uniform(0.6, 1.3))
                   for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            poly(d, S, pts)
    return f


def petals(c: Canvas, seed=5, n=70):
    r = np.random.default_rng(seed)
    for col in [(255, 120, 60), (255, 200, 90)]:
        def f(d, S, w, h):
            for k in range(n // 2):
                x, y, sz = r.uniform(0, 1), r.uniform(0, 0.8), r.uniform(0.006, 0.012)
                ell(d, S, x, y, sz, sz * 0.55)
        c.add(c.mask(f) * 0.9, col, mode="over")


# ---------------------------------------------------------------- the six scenes
SAFFRON, GOLD, BLUE, DEEP = (255, 140, 40), (255, 205, 110), (40, 70, 170), (14, 10, 22)


def scene1(c):  # Hiranyakashipu declares himself God
    c.gradient([(0, (60, 12, 18)), (0.45, (170, 60, 20)), (0.7, (90, 25, 15)), (1, (20, 6, 8))])
    c.glow(0.5, 0.32, 0.35, SAFFRON, 0.9)
    c.rays(0.5, 0.3, GOLD, n=30, strength=0.5, seed=1)
    arch_band(c, 0.14, (30, 8, 10), GOLD, light=(0.5, 0.3))
    pillars(c, [0.08, 0.92], 0.16, (35, 10, 10), GOLD, width=0.1, light=(0.5, 0.3))
    pillars(c, [0.24, 0.76], 0.22, (55, 18, 14), GOLD, width=0.06, light=(0.5, 0.3))
    floor(c, 0.74, (30, 8, 6))
    def throne(d, S, w, h):
        (x0, y0), (x1, y1) = S([(0.3, 0.22), (0.7, 0.55)])
        d.pieslice([x0, y0, x1, y1], 180, 360, fill=255)
        poly(d, S, [(0.3, 0.385), (0.7, 0.385), (0.68, 0.78), (0.32, 0.78)])
        poly(d, S, [(0.22, 0.78), (0.78, 0.78), (0.82, 0.83), (0.18, 0.83)])
    c.silhouette(c.mask(throne), (70, 30, 10), GOLD, light=(0.5, 0.25), glow_r=0.02, glow=0.6)
    c.glow(0.5, 0.45, 0.14, GOLD, 0.35)
    c.silhouette(c.mask(king(0.5, 0.80, 0.62, "raised")), DEEP, (255, 190, 90), light=(0.5, 0.28), glow=1.0)


def scene2(c):  # little Prahlada believes only in Vishnu
    c.gradient([(0, (12, 20, 70)), (0.4, (40, 70, 170)), (0.65, (190, 120, 60)), (1, (25, 15, 25))])
    c.glow(0.5, 0.42, 0.28, (150, 190, 255), 0.75)
    c.glow(0.5, 0.42, 0.12, (255, 235, 180), 0.8)
    c.rays(0.5, 0.42, (200, 220, 255), n=34, strength=0.45, seed=2)
    pillars(c, [0.1, 0.9], 0.12, (12, 18, 45), (150, 180, 255), width=0.09, light=(0.5, 0.42))
    floor(c, 0.72, (15, 14, 30))
    def lotus(d, S, w, h):
        for k in range(9):
            a = math.pi + math.pi * (k + 0.5) / 9
            x, y = 0.5 + math.cos(a) * 0.2, 0.79 + math.sin(a) * 0.05
            poly(d, S, [(0.5 + math.cos(a) * 0.05, 0.79), (x - 0.03, y + 0.01), (x, y - 0.05), (x + 0.03, y + 0.01)])
    c.paint_mask(c.mask(lotus) * 0.85, (255, 130, 150))
    c.silhouette(c.mask(child(0.5, 0.78, 0.6)), (20, 18, 40), (255, 225, 160), light=(0.5, 0.3), glow=1.0)


def scene3(c):  # no punishment can touch his faith
    c.gradient([(0, (25, 5, 8)), (0.5, (120, 30, 10)), (1, (15, 5, 5))])
    c.glow(0.5, 0.6, 0.4, (255, 90, 20), 0.7)
    flames(c, 0.5, 0.74, 0.34, 0.06, seed=3)
    c.glow(0.5, 0.55, 0.17, (140, 200, 255), 0.65)
    c.glow(0.5, 0.55, 0.08, (255, 250, 220), 0.6)
    c.silhouette(c.mask(child(0.5, 0.75, 0.55)), (25, 20, 45), (190, 220, 255), light=(0.5, 0.35), glow=1.0)
    flames(c, 0.5, 0.86, 0.42, 0.04, seed=4, n=40)


def scene4(c):  # "Where is your Vishnu?" the king strikes the pillar
    c.gradient([(0, (20, 8, 30)), (0.45, (110, 40, 40)), (0.75, (60, 20, 20)), (1, (10, 5, 8))])
    c.glow(0.32, 0.4, 0.25, SAFFRON, 0.55)
    floor(c, 0.76, (18, 6, 8))
    def pillar(d, S, w, h):
        poly(d, S, [(0.2, 0.05), (0.44, 0.05), (0.44, 0.95), (0.2, 0.95)])
        poly(d, S, [(0.17, 0.05), (0.47, 0.05), (0.44, 0.09), (0.2, 0.09)])
        poly(d, S, [(0.17, 0.9), (0.47, 0.9), (0.47, 0.95), (0.17, 0.95)])
    c.silhouette(c.mask(pillar), (55, 35, 30), GOLD, light=(0.7, 0.3), glow_r=0.01, glow=0.3)
    def cracks(d, S, w, h):
        r = np.random.default_rng(7)
        for k in range(7):
            x, y = 0.33, 0.42
            pts = [(x, y)]
            a = r.uniform(0, 2 * math.pi)
            for _ in range(6):
                a += r.uniform(-0.6, 0.6)
                x, y = x + math.cos(a) * 0.035, y + math.sin(a) * 0.05
                pts.append((min(max(x, 0.21), 0.43), y))
            line(d, S, pts, 0.004 * w)
    cm = c.mask(cracks)
    cmb = np.asarray(Image.fromarray((cm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    c.add(np.clip(cmb * 2.2, 0, 1), (255, 170, 60))
    c.add(cm, (255, 240, 190), mode="over")
    c.glow(0.33, 0.42, 0.06, (255, 230, 160), 0.9)
    c.silhouette(c.mask(king(0.68, 0.84, 0.6, "strike", mace=True)), DEEP, SAFFRON, light=(0.33, 0.42), glow=0.8)
    c.silhouette(c.mask(child(0.86, 0.9, 0.3)), (20, 15, 35), (200, 210, 255), light=(0.33, 0.42), glow=0.6)


def scene5(c):  # Narasimha bursts from the pillar
    c.gradient([(0, (60, 20, 10)), (0.4, (230, 140, 40)), (0.7, (120, 40, 15)), (1, (20, 6, 4))])
    c.glow(0.5, 0.42, 0.45, (255, 200, 90), 1.0)
    c.glow(0.5, 0.42, 0.18, (255, 250, 225), 1.0)
    c.rays(0.5, 0.42, (255, 230, 160), n=44, strength=0.9, seed=5)
    def broken(d, S, w, h):
        poly(d, S, [(0.36, 0.72), (0.64, 0.72), (0.66, 1.0), (0.34, 1.0)])
        poly(d, S, [(0.36, 0.72), (0.42, 0.66), (0.47, 0.71), (0.53, 0.64), (0.58, 0.7), (0.64, 0.72)])
    c.silhouette(c.mask(broken), (50, 25, 15), GOLD, light=(0.5, 0.4), glow=0.4)
    c.silhouette(c.mask(burst_fragments(c, 0.5, 0.45)), (60, 30, 15), (255, 220, 140), light=(0.5, 0.45), glow=0.5)
    c.silhouette(c.mask(narasimha(0.5, 0.74, 0.62, "burst")), (40, 14, 6), (255, 240, 190),
                 light=(0.5, 0.42), glow=1.0, rim_w=0.008)


def scene6(c):  # faith prevails, Narasimha blesses Prahlada
    c.gradient([(0, (15, 25, 80)), (0.35, (60, 90, 190)), (0.6, (230, 160, 70)), (1, (30, 15, 20))])
    c.glow(0.5, 0.33, 0.33, (255, 215, 120), 0.9)
    def halo(d, S, w, h):
        for r, wd in [(0.27, 0.006), (0.23, 0.003), (0.31, 0.002)]:
            (x0, y0), (x1, y1) = S([(0.5 - r, 0.33 - r * w / h), (0.5 + r, 0.33 + r * w / h)])
            d.ellipse([x0, y0, x1, y1], outline=255, width=int(wd * w))
    c.add(c.mask(halo), (255, 235, 170))
    c.rays(0.5, 0.33, (255, 240, 200), n=30, strength=0.55, seed=6)
    pillars(c, [0.07, 0.93], 0.1, (20, 22, 55), GOLD, width=0.09, light=(0.5, 0.33))
    floor(c, 0.76, (25, 15, 20))
    c.silhouette(c.mask(narasimha(0.56, 0.74, 0.58, "bless")), (45, 25, 30), (255, 230, 170), light=(0.5, 0.3), glow=0.9)
    c.silhouette(c.mask(child(0.22, 0.9, 0.42, kneel=True)), (20, 18, 40), (255, 225, 160), light=(0.5, 0.33), glow=0.9)
    petals(c)


STORIES = {"prahlada": [scene1, scene2, scene3, scene4, scene5, scene6]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story", choices=STORIES)
    ap.add_argument("out", type=Path)
    ap.add_argument("--w", type=int, default=1350)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    W = a.w
    H = W * 16 // 9
    for i, fn in enumerate(STORIES[a.story], 1):
        c = Canvas(W, H, seed=i)
        fn(c)
        c.finish(a.out / f"shot{i}.jpg")
        print("shot", i, flush=True)
