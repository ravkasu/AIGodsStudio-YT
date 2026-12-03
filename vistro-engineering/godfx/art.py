"""The god artwork: a code-drawn SVG silhouette (rim-lit) or an AI painting."""
from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .util import blur, resize, rgb


def svg_to_image(path: Path, height: int) -> Image.Image:
    import resvg_py

    data = resvg_py.svg_to_bytes(svg_path=str(path), height=height)
    if not isinstance(data, (bytes, bytearray)):
        data = bytes(data)
    return Image.open(io.BytesIO(data)).convert("RGBA")


class Art:
    """Holds the artwork pre-shaded at output resolution, cropped to its bounding box."""

    def __init__(self, spec: dict, root: Path, W: int, H: int):
        self.spec, self.W, self.H = spec, W, H
        self.fullframe = False
        self.glow_half = None
        self.rim = None
        if "image" in spec and spec.get("fit", "cover") == "cover":
            self._painting(root / spec["image"])
        elif "image" in spec:
            im = Image.open(root / spec["image"]).convert("RGBA")
            h = int(float(spec.get("height", 0.5)) * H)
            im = im.resize((max(1, im.width * h // im.height), h), Image.LANCZOS)
            self._place(im, painted=True)
        else:
            h = int(float(spec.get("height", 0.5)) * H)
            self._place(svg_to_image(root / spec["svg"], h), painted=False)

    # --- painting that fills the frame -----------------------------------------------------
    def _painting(self, path: Path):
        im = Image.open(path).convert("RGB")
        W, H = self.W, self.H
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((l, t, l + W, t + H))
        if s > 1.2:  # upscaled: restore crispness
            im = im.filter(ImageFilter.UnsharpMask(radius=max(1, round(s)), percent=70, threshold=2))
        self.fullframe = True
        self.rgb = np.asarray(im, np.float32) / 255
        self.alpha = None
        self.x0 = self.y0 = 0

    # --- a placed cut-out (SVG silhouette or a transparent PNG) ----------------------------
    def _place(self, im: Image.Image, painted: bool):
        spec, W, H = self.spec, self.W, self.H
        a = np.asarray(im, np.float32) / 255
        col, alpha = a[..., :3], a[..., 3]
        h, w = alpha.shape
        pad = int(0.12 * W)
        P = lambda arr: np.pad(arr, ((pad, pad), (pad, pad)) + ((0, 0),) * (arr.ndim - 2))
        alpha, col = P(alpha), P(col)
        if not painted:
            col, self.rim = self._shade(alpha, col)
        cx, by = float(spec.get("x", 0.5)) * W, float(spec.get("y", 0.85)) * H
        self.x0, self.y0 = int(cx - w / 2) - pad, int(by - h) - pad
        self.rgb, self.alpha = col.astype(np.float32), alpha.astype(np.float32)
        # outer glow, added as light behind the figure (half resolution, full frame)
        g = spec.get("glow")
        if g:
            gl = blur(alpha, W * float(g.get("radius", 0.02)))
            gl = (gl * float(g.get("strength", 1.0)))[..., None] * rgb(g.get("color", "#ffd080"))
            canvas = np.zeros((H, W, 3), np.float32)
            self._paste(canvas, gl.astype(np.float32), None)
            self.glow_half = resize(canvas, W // 2, H // 2)

    def _shade(self, alpha: np.ndarray, col: np.ndarray) -> np.ndarray:
        """Dark body, bright rim on the side facing the light, faint rim all round."""
        spec, W = self.spec, self.W
        fill = rgb(spec.get("fill", "#0a0a14"))
        rim_c = rgb(spec.get("rim", "#ffe0a0"))
        lx, ly = spec.get("light_from", [0, -1])
        k = max(2, int(W * float(spec.get("rim_width", 0.004))))
        # each pixel sees its neighbour toward the light; where that is empty, the edge is lit
        shifted = np.roll(np.roll(alpha, int(round(-ly * k)), 0), int(round(-lx * k)), 1)
        key = np.clip(alpha - shifted, 0, 1)
        key = blur(key, k * 0.6) * 1.6
        edge = np.clip(alpha - blur(alpha, k * 1.2), 0, 1) * 1.2
        inner = blur(key, k * 6) * 0.8
        # the SVG's own colours (e.g. a moon or jewels drawn in colour) show through softly
        own = col * np.clip(col.max(axis=-1, keepdims=True) - 0.15, 0, 1) * 1.5
        body = fill * (1 + inner[..., None] * 3) + own
        rim = rim_c * (key + edge * 0.35)[..., None]
        return body.astype(np.float32), rim.astype(np.float32)

    def _paste(self, canvas: np.ndarray, layer: np.ndarray, alpha):
        H, W = canvas.shape[:2]
        h, w = layer.shape[:2]
        x0, y0 = self.x0, self.y0
        xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(W, x0 + w), min(H, y0 + h)
        if xa >= xb or ya >= yb:
            return
        src = layer[ya - y0:yb - y0, xa - x0:xb - x0]
        if alpha is None:
            canvas[ya:yb, xa:xb] += src
        else:
            a = alpha[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
            canvas[ya:yb, xa:xb] = canvas[ya:yb, xa:xb] * (1 - a) + src * a

    def composite(self, img: np.ndarray, sec: float = 0.0) -> np.ndarray:
        if self.fullframe:
            return img + self.rgb  # painting is the base; back layers add light under it
        rgb_ = self.rgb
        if self.rim is not None:
            k = float(self.spec.get("rim_level", 1.0))
            ev = self.spec.get("rim_events")
            if ev:
                from .layers import envelope
                k += float(ev.get("gain", 3.0)) * envelope(sec, ev["times"], float(ev.get("decay", 0.3)))
            rgb_ = rgb_ + self.rim * k
        self._paste(img, rgb_, self.alpha)
        return img
