"""FFmpeg helpers."""
from __future__ import annotations

import functools
import json
import platform
import subprocess
from pathlib import Path


def run(cmd: list[str], quiet: bool = True):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        tail = "\n".join((p.stderr or "").strip().splitlines()[-25:])
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(cmd[:6])} …\n{tail}")
    return p


def ffprobe(path: Path) -> dict:
    p = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(p.stdout)


def ffprobe_duration(path: Path) -> float:
    return float(ffprobe(path)["format"]["duration"])


def stream_info(path: Path) -> dict:
    info = ffprobe(path)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    return {
        "width": v.get("width"), "height": v.get("height"), "video_codec": v.get("codec_name"),
        "fps": v.get("r_frame_rate"), "video_duration": float(v.get("duration", 0) or 0),
        "audio_codec": a.get("codec_name"), "audio_duration": float(a.get("duration", 0) or 0),
        "container_duration": float(info["format"]["duration"]),
        "size_mb": round(int(info["format"]["size"]) / 1e6, 1),
    }


@functools.lru_cache(maxsize=1)
def _encoders() -> str:
    try:
        return run(["ffmpeg", "-hide_banner", "-encoders"]).stdout
    except Exception:  # noqa: BLE001
        return ""


def video_codec_args(vcfg: dict) -> tuple[list[str], str]:
    """Pick encoder. 'auto' = h264_videotoolbox on macOS when present, else libx264."""
    enc = vcfg.get("encoder", "auto")
    if enc == "auto":
        enc = "h264_videotoolbox" if platform.system() == "Darwin" and "h264_videotoolbox" in _encoders() else "libx264"
    if enc == "h264_videotoolbox":
        b = vcfg.get("videotoolbox_bitrate", "45M")
        return ["-c:v", "h264_videotoolbox", "-b:v", b, "-maxrate", b, "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-allow_sw", "1"], enc
    return ["-c:v", "libx264", "-preset", vcfg.get("x264_preset", "medium"), "-crf", str(vcfg.get("crf", 18)),
            "-profile:v", "high", "-level", "5.2", "-pix_fmt", "yuv420p"], "libx264"
