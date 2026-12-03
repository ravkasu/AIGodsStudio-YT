"""AIGodsStudio renderer.

  python -m godfx scenes/<id>.json                 # 4K 2160x3840 video -> output/<id>_4k.mp4
  python -m godfx scenes/<id>.json --preview       # quick 540x960 check -> output/<id>_preview.mp4
  python -m godfx scenes/<id>.json --size 4k-wide  # 16:9 3840x2160 (also 1080-wide, preview-wide)
  python -m godfx scenes/<id>.json --still 2       # one frame as PNG (fast look)
  python -m godfx scenes/<id>.json --music music/track.mp3   # licensed track instead of the built-in score
"""
from __future__ import annotations

import argparse
import json
import tempfile
import time
from pathlib import Path

from . import audio, render


def main():
    ap = argparse.ArgumentParser(prog="godfx")
    ap.add_argument("scene", type=Path)
    ap.add_argument("--preview", action="store_true", help="540x960 quick render")
    ap.add_argument("--size", choices=list(render.SIZES), default=None)
    ap.add_argument("--still", type=float, default=None, help="render one frame at this second")
    ap.add_argument("--seconds", type=float, default=None, help="override the duration")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--music", type=Path, default=None, help="licensed music file to use")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()

    scene = json.loads(a.scene.read_text())
    sid = scene.get("id", a.scene.stem)
    size = a.size or ("preview" if a.preview else "4k")
    out_dir = render.ROOT / "output"
    t0 = time.time()
    if a.still is not None:
        out = a.out or out_dir / f"{sid}_{size}_{a.still:g}s.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        render.still(a.scene, out, size, a.still)
    else:
        music = a.music
        if music is None and scene.get("music", {}).get("source", "score") == "score":
            m = scene.get("music", {})
            music = Path(tempfile.gettempdir()) / f"{sid}_score.wav"
            audio.synth(music, a.seconds or float(scene.get("duration", 18)),
                        key=m.get("key", "C#"), mood=m.get("mood", "calm"), seed=int(scene.get("seed", 7)),
                        hits=m.get("hits"), thunder=m.get("thunder"))
        out = a.out or out_dir / f"{sid}_{'4k' if size == '4k' else size}.mp4"
        render.render(a.scene, out, size, a.workers, a.seconds, music)
    print(f"Done: {out}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
