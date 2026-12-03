"""Voiceover synthesis. Each script line is synthesised separately so caption timing is exact.
Order: edge-tts (configured voice) -> macOS `say` (if a voice for the language exists) -> timed silence.
The source actually used is returned and stored in the manifest."""
from __future__ import annotations

import asyncio
import os
import platform
import shutil
import subprocess
import wave
from pathlib import Path

from .media import ffprobe_duration, run

SR = 48000
GAP = 0.35        # pause between lines
LEAD_IN = 0.6     # silence before first line


def _to_wav(src: Path, dst: Path):
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(dst)])


async def _edge_line(text, voice, rate, out: Path, sem):
    import edge_tts
    async with sem:
        last = None
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, voice, rate=rate)
                await comm.save(str(out))
                if out.exists() and out.stat().st_size > 1000:
                    return
                last = RuntimeError("empty audio")
            except Exception as e:  # noqa: BLE001
                last = e
            await asyncio.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"edge-tts failed for line: {last}")


def _edge_all(lines, voice, rate, tmp: Path):
    async def main():
        sem = asyncio.Semaphore(4)
        outs = [tmp / f"line_{i:03d}.mp3" for i in range(len(lines))]
        await asyncio.gather(*[_edge_line(t, voice, rate, o, sem) for t, o in zip(lines, outs)])
        return outs
    return asyncio.run(main())


def _say_voice(lang: str):
    if platform.system() != "Darwin" or not shutil.which("say"):
        return None
    try:
        listing = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, timeout=20).stdout
    except Exception:  # noqa: BLE001
        return None
    want = ["te_IN"] if lang == "te" else ["en_IN", "en_GB", "en_US"]
    for loc in want:
        for row in listing.splitlines():
            if f" {loc} " in row or row.split("#")[0].strip().endswith(loc):
                return row.split("  ")[0].strip()
    return None


def _say_all(lines, voice, tmp: Path):
    outs = []
    for i, t in enumerate(lines):
        o = tmp / f"line_{i:03d}.aiff"
        run(["say", "-v", voice, "-o", str(o), t])
        outs.append(o)
    return outs


def _estimate_seconds(text: str, lang: str) -> float:
    # rough speaking rate; Telugu syllable-dense
    cps = 11.0 if lang == "te" else 14.0
    return max(1.6, len(text) / cps)


def synthesize(lines: list[str], channel: dict, workdir: Path) -> dict:
    """Returns {"wav": Path, "duration": float, "cues": [...], "source": str, "detail": str}."""
    tmp = workdir / "_tts"
    tmp.mkdir(parents=True, exist_ok=True)
    lang, voice, rate = channel["language"], channel.get("voice"), channel.get("voice_rate", "+0%")
    source, detail, files = None, "", None
    if os.environ.get("AIGODS_FORCE_TTS_FALLBACK") != "1":
        try:
            files = _edge_all(lines, voice, rate, tmp)
            source, detail = "edge-tts", voice
        except Exception as e:  # noqa: BLE001
            detail = f"edge-tts unavailable ({type(e).__name__}: {str(e)[:120]})"
            print(f"  [tts] {detail}")
    else:
        detail = "edge-tts skipped (AIGODS_FORCE_TTS_FALLBACK=1)"
    if files is None:
        sv = _say_voice(lang)
        if sv:
            try:
                files = _say_all(lines, sv, tmp)
                source, detail = "macos-say", f"{sv}; {detail}"
            except Exception as e:  # noqa: BLE001
                detail += f"; say failed: {e}"
    # Build one wav with exact cue times
    out = workdir / "voice.wav"
    cues, t = [], LEAD_IN
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"\x00\x00" * int(SR * LEAD_IN))
        for i, text in enumerate(lines):
            if files:
                seg = tmp / f"seg_{i:03d}.wav"
                _to_wav(files[i], seg)
                with wave.open(str(seg), "rb") as r:
                    frames = r.readframes(r.getnframes())
                dur = len(frames) / 2 / SR
            else:
                dur = _estimate_seconds(text, lang)
                frames = b"\x00\x00" * int(SR * dur)
            w.writeframes(frames)
            cues.append({"start": round(t, 3), "end": round(t + dur, 3), "text": text})
            t += dur
            w.writeframes(b"\x00\x00" * int(SR * GAP))
            t += GAP
    if files is None:
        source = "fallback-silent"
        detail = (detail + "; narration is SILENT, captions only. Re-generate when edge-tts works.").strip("; ")
    shutil.rmtree(tmp, ignore_errors=True)
    return {"wav": out, "duration": ffprobe_duration(out), "cues": cues, "source": source, "detail": detail}


def write_srt(cues, path: Path):
    def ts(x):
        ms = int(round(x * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n")
