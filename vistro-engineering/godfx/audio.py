"""Original, copyright-free soundtrack: tanpura-style drone, low pad, deep hits, simple reverb.

Made from scratch with maths, so there is nothing to license. You can always use a
licensed track instead with --music.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
NOTES = {"C": 130.81, "C#": 138.59, "D": 146.83, "D#": 155.56, "E": 164.81, "F": 174.61,
         "F#": 185.00, "G": 196.00, "G#": 207.65, "A": 220.00, "A#": 233.08, "B": 246.94}


def _pluck(f: float, dur: float, rng) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for h in range(1, 14):
        # jawari buzz: upper harmonics swell and fade slowly
        env = np.exp(-t / (2.6 / (1 + 0.08 * h))) * (1 - np.exp(-t * (40 / h)))
        bloom = 1 + 0.6 * np.sin(np.pi * np.clip(t / (0.5 + 0.12 * h), 0, 1))
        out += env * bloom * np.sin(2 * np.pi * f * h * t * (1 + rng.normal(0, 0.0003))) / h ** 0.9
    return out


def _hit(dur: float = 3.0) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    f = 38 + 45 * np.exp(-t * 7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 1.4) * 0.9


def _reverb(x: np.ndarray, seconds: float = 2.4, mix: float = 0.35, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / seconds)
    ir[0] = 0
    ir /= np.sqrt((ir ** 2).sum())
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
    return x * (1 - mix) + wet * mix * 2


def _thunder(rng, dur: float = 4.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    brown = np.cumsum(rng.standard_normal(n))
    brown -= np.convolve(brown, np.ones(2000) / 2000, mode="same")  # remove drift
    brown /= np.abs(brown).max() + 1e-9
    rumble = brown * np.exp(-t / 1.3) * (1 - np.exp(-t * 30))
    crack = rng.standard_normal(n) * np.exp(-t / 0.08) * 0.5
    crack = np.diff(crack, prepend=0)  # brighter
    return rumble * 0.9 + crack * 0.6


def synth(path: Path, duration: float, key: str = "C#", mood: str = "calm", seed: int = 1,
          hits: list | None = None, thunder: list | None = None) -> Path:
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    f0 = NOTES.get(key, NOTES["C#"]) / 2
    L = np.zeros(n)
    R = np.zeros(n)
    # tanpura cycle: Pa, Sa', Sa', Sa (low)
    cycle = [f0 * 1.5, f0 * 2, f0 * 2, f0]
    step = 0.75 if mood == "calm" else 0.55
    t, k = 0.4, 0
    while t < duration:
        p = _pluck(cycle[k % 4], 4.0, rng) * 0.22
        i = int(t * SR)
        j = min(n, i + len(p))
        pan = 0.35 + 0.3 * (k % 2)
        L[i:j] += p[: j - i] * (1 - pan)
        R[i:j] += p[: j - i] * pan
        t += step
        k += 1
    # low pad (Sa and Pa), slowly breathing
    tt = np.arange(n) / SR
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt / duration - np.pi / 2)
    pad = (np.sin(2 * np.pi * f0 / 2 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 0.75 * tt)
           + 0.25 * np.sin(2 * np.pi * f0 * tt * 1.001)) * 0.18 * swell
    L += pad
    R += pad
    # deep hits: on the downbeat, then every 4 (calm) or 2 (epic) cycles
    if hits is None:
        every = step * 4 * (4 if mood == "calm" else 2)
        hits = list(np.arange(0.0, duration - 1, every))
    for k, t in enumerate(hits):
        h = _hit() * (0.9 if k == 0 else 0.6)
        i = int(t * SR)
        j = min(n, i + len(h))
        L[i:j] += h[: j - i]
        R[i:j] += h[: j - i]
    for t in thunder or []:
        th = _thunder(rng) * 0.8
        i = int(t * SR)
        j = min(n, i + len(th))
        L[i:j] += th[: j - i]
        R[i:j] += np.roll(th, 300)[: j - i]
    L, R = _reverb(L, seed=seed), _reverb(R, seed=seed + 1)
    # fades and normalise to -1 dBFS
    fade = np.ones(n)
    fi, fo = int(0.3 * SR), int(2.0 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    st = np.stack([L * fade, R * fade], axis=1)
    st *= 0.89 / (np.abs(st).max() + 1e-9)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return path
