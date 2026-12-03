"""True-4K FFmpeg renders. Audio and video are cut to the same exact duration and verified."""
from __future__ import annotations

import shutil
import time
from pathlib import Path

from . import config, music, tts, visuals
from .media import run, stream_info, video_codec_args

TAIL = 1.8  # music tail after the last spoken line


def _drift_filter(w, h, fps):
    return (f"[0:v]fps={fps},crop={w}:{h}:x='(iw-ow)/2+(iw-ow)/2*sin(2*PI*t/47)':"
            f"y='(ih-oh)/2+(ih-oh)/2*cos(2*PI*t/61)',setsar=1,format=yuv420p[bg]")


def _encode(cmd_inputs, filt, maps, duration, out: Path, vcfg):
    vargs, enc = video_codec_args(vcfg)
    cmd = (["ffmpeg", "-y", "-v", "error", "-stats_period", "5"] + cmd_inputs +
           ["-filter_complex", filt] + maps + vargs +
           ["-r", str(vcfg["fps"]), "-c:a", "aac", "-b:a", vcfg.get("audio_bitrate", "320k"), "-ar", "48000",
            "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out)])
    t0 = time.time()
    try:
        run(cmd)
    except RuntimeError:
        if enc != "libx264":  # hardware encoder hiccup: retry in software
            vcfg2 = dict(vcfg, encoder="libx264")
            return _encode(cmd_inputs, filt, maps, duration, out, vcfg2)
        raise
    return enc, round(time.time() - t0, 1)


def _verify(out: Path, w, h, duration) -> dict:
    info = stream_info(out)
    problems = []
    if (info["width"], info["height"]) != (w, h):
        problems.append(f"resolution {info['width']}x{info['height']} != {w}x{h}")
    if abs(info["video_duration"] - duration) > 0.15:
        problems.append(f"video {info['video_duration']:.2f}s vs target {duration:.2f}s")
    if abs(info["audio_duration"] - duration) > 0.15:
        problems.append(f"audio {info['audio_duration']:.2f}s vs target {duration:.2f}s")
    info["av_sync_ok"] = not problems
    info["problems"] = problems
    if problems:
        raise RuntimeError("Render verification failed: " + "; ".join(problems))
    return info


def render_voiceover(item_dir: Path, channel: dict, content: dict, kind: str, seed: str, max_seconds=None) -> dict:
    vcfg = config.pipeline_config()["video"]
    w, h = vcfg["short_size"] if kind == "short" else vcfg["long_size"]
    work = item_dir / "_work"
    work.mkdir(exist_ok=True)
    lines = content["script_lines"]
    print(f"  [tts] {len(lines)} lines with {channel.get('voice')}")
    voice = tts.synthesize(lines, channel, work)
    duration = round(voice["duration"] + TAIL, 3)
    if max_seconds:
        duration = min(duration, float(max_seconds))
    tts.write_srt([c for c in voice["cues"] if c["start"] < duration], item_dir / "captions.srt")
    print(f"  [music] bed {duration:.1f}s")
    bed = work / "music.wav"
    minfo = music.build_bed(channel, seed, duration, bed, style="om")
    print("  [gfx] background + caption frames")
    bg = work / "background.png"
    binfo = visuals.make_background(channel, seed, w, h, bg)
    accent = tuple(channel.get("accent_color", (255, 196, 80)))
    title_for_frame = content["title"] if kind == "short" else ""
    cap_list, cues = visuals.caption_frames(voice["cues"], (w, h), channel["language"], title_for_frame, work, kind, accent)
    if kind == "long":
        visuals.thumbnail(bg, content["title"], item_dir / "thumbnail.jpg", accent)
    mv = float(channel.get("music_volume", 0.16))
    filt = (_drift_filter(w, h, vcfg["fps"]) + ";"
            "[1:v]format=rgba[cap];[bg][cap]overlay=0:0:format=auto:shortest=0,format=yuv420p[v];"
            "[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,asplit=2[vo1][vo2];"
            f"[3:a]volume={mv}[mus];"
            "[mus][vo1]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=500[duck];"
            "[duck][vo2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11,"
            "aresample=48000[a]")
    out = item_dir / "video.mp4"
    print(f"  [ffmpeg] encoding {w}x{h} {duration:.1f}s …")
    enc, secs = _encode(["-loop", "1", "-framerate", str(vcfg["fps"]), "-i", str(bg),
                         "-f", "concat", "-safe", "0", "-i", str(cap_list),
                         "-i", str(voice["wav"]), "-i", str(bed)],
                        filt, ["-map", "[v]", "-map", "[a]"], duration, out, vcfg)
    info = _verify(out, w, h, duration)
    keep_bg = item_dir / "background.png"
    shutil.copy2(bg, keep_bg)
    shutil.rmtree(work, ignore_errors=True)
    return {"video": out.name, "duration_seconds": duration, "voice_duration_seconds": round(voice["duration"], 3),
            "tts_source": voice["source"], "tts_detail": voice["detail"], "caption_cues": len(cues),
            "caption_layout": "raqm" if visuals.raqm_ok() else "basic", **minfo, **binfo,
            "encoder": enc, "render_seconds": secs, "verify": info}


VIZ = {
    "wave": "showwaves=s={vw}x{vh}:mode=cline:draw=full:rate={fps}:colors=0xFFC86E|0xFF8C3A:scale=sqrt",
    "bars": "showfreqs=s={vw}x{vh}:mode=bar:ascale=sqrt:fscale=log:win_size=2048:colors=0xFFC04D|0xFF7A00",
    "scope": "avectorscope=s={vh}x{vh}:mode=polar:draw=line:scale=sqrt:zoom=2:rc=255:gc=190:bc=90:rf=10:gf=10:bf=10:rate={fps}",
}
STYLE_TO_VIZ = {"flute": "wave", "bells": "bars", "om": "scope", "sitar": "bars", "veena": "wave", "shiva": "scope"}


def render_music(item_dir: Path, channel: dict, content: dict, kind: str, seed: str, max_seconds=None) -> dict:
    vcfg = config.pipeline_config()["video"]
    w, h = vcfg["short_size"] if kind == "short" else vcfg["long_size"]
    work = item_dir / "_work"
    work.mkdir(exist_ok=True)
    duration = float(channel["long_target_seconds"] if kind == "long" else channel["short_target_seconds"])
    if max_seconds:
        duration = min(duration, float(max_seconds))
    style = content.get("visual_style", "flute")
    print(f"  [music] {duration:.0f}s ({style})")
    bed = work / "music.wav"
    minfo = music.build_bed(channel, seed, duration, bed, style=style)
    bg = work / "background.png"
    binfo = visuals.make_background(channel, seed, w, h, bg)
    accent = tuple(channel.get("accent_color", (120, 200, 255)))
    ov = visuals.music_overlay((w, h), content["title"], content.get("hook_text", ""), work, accent)
    if kind == "long":
        visuals.thumbnail(bg, content["title"], item_dir / "thumbnail.jpg", accent)
    viz = STYLE_TO_VIZ.get(style, "wave")
    # visualiser drawn at half resolution then upscaled (lanczos) for speed
    vw, vh = (w // 2, int(h * 0.16)) if h > w else (w // 2, int(h * 0.22))
    vw, vh = vw // 2 * 2, vh // 2 * 2
    vf = VIZ[viz].format(vw=vw, vh=vh, fps=vcfg["fps"])
    # showwaves/showfreqs/avectorscope already draw on a transparent background.
    # (colorkey is avoided: on FFmpeg 6.1 it shifts colours at these sizes.)
    alpha = ""
    up_w, up_h = (w, vh * 2) if viz != "scope" else (vh * 2, vh * 2)
    y = int(h * 0.55) if h > w else int(h * 0.62)
    filt = (_drift_filter(w, h, vcfg["fps"]) + ";"
            f"[2:a]asplit=2[aviz][aout];[aviz]{vf},format=rgba{alpha},"
            f"scale={up_w}:{up_h}:flags=lanczos[viz];"
            f"[bg][viz]overlay=(W-w)/2:{y}:format=auto[b2];"
            "[1:v]format=rgba[ov];[b2][ov]overlay=0:0:format=auto,format=yuv420p[v];"
            "[aout]anull[a]")
    out = item_dir / "video.mp4"
    print(f"  [ffmpeg] encoding {w}x{h} {duration:.0f}s, visualiser={viz} …")
    enc, secs = _encode(["-loop", "1", "-framerate", str(vcfg["fps"]), "-i", str(bg),
                         "-loop", "1", "-framerate", str(vcfg["fps"]), "-i", str(ov),
                         "-i", str(bed)], filt, ["-map", "[v]", "-map", "[a]"], duration, out, vcfg)
    info = _verify(out, w, h, duration)
    shutil.copy2(bg, item_dir / "background.png")
    shutil.rmtree(work, ignore_errors=True)
    return {"video": out.name, "duration_seconds": duration, "tts_source": "none (instrumental)",
            "visualizer": viz, **minfo, **binfo, "encoder": enc, "render_seconds": secs, "verify": info}
