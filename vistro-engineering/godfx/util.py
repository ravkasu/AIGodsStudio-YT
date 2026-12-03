"""Small numeric helpers: tileable noise, bilinear sampling, blur, resizing, colours."""
from __future__ import annotations

import numpy as np
from PIL import Image

TAU = 2 * np.pi


def rgb(c) -> np.ndarray:
    """'#ff8800', [255,136,0] or [1.0,0.5,0] -> float32 array 0..1 (values may exceed 1 for HDR glow)."""
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    a = np.asarray(c, np.float32)
    return a / 255 if a.max() > 4 else a


def tileable_fbm(size: int = 512, cells: int = 4, octaves: int = 5, seed: int = 0,
                 persistence: float = 0.55) -> np.ndarray:
    """Seamlessly tiling fractal noise in 0..1."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > size // 2:
            break
        g = rng.random((c, c), dtype=np.float32)
        big = Image.fromarray(np.tile(g, (3, 3))).resize((size * 3, size * 3), Image.BICUBIC)
        acc += amp * np.asarray(big, np.float32)[size:2 * size, size:2 * size]
        total += amp
        amp *= persistence
    acc /= total
    lo, hi = np.percentile(acc, 1), np.percentile(acc, 99)
    return np.clip((acc - lo) / (hi - lo + 1e-6), 0, 1).astype(np.float32)


def sample(tex: np.ndarray, Y: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Bilinear, wrapping lookup of a square texture at float pixel coords."""
    s = tex.shape[0]
    y0 = np.floor(Y)
    x0 = np.floor(X)
    fy = (Y - y0).astype(np.float32)
    fx = (X - x0).astype(np.float32)
    y0 = y0.astype(np.int64) % s
    x0 = x0.astype(np.int64) % s
    y1 = (y0 + 1) % s
    x1 = (x0 + 1) % s
    a = tex[y0, x0]
    b = tex[y0, x1]
    c = tex[y1, x0]
    d = tex[y1, x1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def resize(arr: np.ndarray, w: int, h: int, method=Image.BILINEAR) -> np.ndarray:
    """Resize a float32 HxW or HxWxC array."""
    if arr.ndim == 2:
        return np.asarray(Image.fromarray(arr.astype(np.float32)).resize((w, h), method), np.float32)
    return np.stack([resize(arr[..., i], w, h, method) for i in range(arr.shape[2])], axis=-1)


def blur(arr: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian blur via FFT (used for one-off precomputation, not per frame)."""
    if sigma <= 0:
        return arr
    if arr.ndim == 3:
        return np.stack([blur(arr[..., i], sigma) for i in range(arr.shape[2])], axis=-1)
    h, w = arr.shape
    pad = int(3 * sigma) + 1
    a = np.pad(arr, pad, mode="edge")
    H, W = a.shape
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.rfftfreq(W)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    out = np.fft.irfft2(np.fft.rfft2(a) * g, s=a.shape)
    return out[pad:pad + h, pad:pad + w].astype(np.float32)


def soft_blur(arr: np.ndarray, factor: int) -> np.ndarray:
    """Cheap per-frame blur: shrink then grow back."""
    if factor <= 1:
        return arr
    h, w = arr.shape[:2]
    small = resize(arr, max(1, w // factor), max(1, h // factor), Image.BOX)
    return resize(small, w, h, Image.BILINEAR)


def band(v: np.ndarray, y0: float, y1: float, feather: float) -> np.ndarray:
    """1 inside [y0, y1], fading out over `feather` on both sides."""
    f = max(feather, 1e-4)
    return np.clip(np.minimum((v - (y0 - f)) / f, ((y1 + f) - v) / f), 0, 1)


def catmull_rom(points: list, samples: int = 24) -> np.ndarray:
    """Smooth curve through points (list of [x, y])."""
    p = np.asarray(points, np.float32)
    if len(p) < 3:
        return p
    p = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, samples, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2])
    return np.asarray(out, np.float32)
