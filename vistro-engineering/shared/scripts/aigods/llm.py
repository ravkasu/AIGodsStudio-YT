"""Script/title/description/tags via local FreeLLMAPI, with offline fallback bank.
Returns content plus source = "freellmapi" | "fallback" (and the reason when fallback)."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from . import config, fallback_bank

TELUGU_RE = re.compile(r"[ఀ-౿]")


def _prompt(channel: dict, kind: str, avoid_topics: list[str]) -> list[dict]:
    lang = channel["language"]
    if channel["type"] == "music":
        target = channel["long_target_seconds"] if kind == "long" else channel["short_target_seconds"]
        user = (
            "Create YouTube metadata for a Hindu devotional / trending instrumental music video "
            f"({'YouTube Short, vertical' if kind == 'short' else f'long video about {round(target/60)} minutes'}), no vocals. "
            "Return ONLY a JSON object with keys: title (max 90 chars, 1 emoji ok), description (2-4 short lines plus 3-5 hashtags"
            f"{', include #shorts' if kind == 'short' else ''}), tags (10-15 strings), topic (short theme name), "
            "visual_style (one of: flute, bells, om, sitar, veena, shiva), hook_text (max 5 words for on-screen text)."
        )
    else:
        words = 95 if kind == "short" else int(channel["long_target_seconds"] * 2.1)
        lang_name = "Telugu (Telugu script only, natural spoken Telugu)" if lang == "te" else "English (Indian audience)"
        user = (
            f"Write a Hindu devotional voiceover in {lang_name} for a "
            f"{'YouTube Short (about 45 seconds)' if kind == 'short' else 'long YouTube video'}. "
            f"About {words} words, respectful, accurate to the Puranas/Itihasas, a strong first-line hook, "
            "end with a short mantra or blessing. No stage directions, no emojis inside the script. "
            + (f"Avoid these recently used topics: {', '.join(avoid_topics)}. " if avoid_topics else "")
            + "Return ONLY a JSON object with keys: title (max 90 chars, in the same language, 1 emoji ok), "
            "description (3-5 lines in the same language plus 3-5 hashtags"
            f"{', include #shorts' if kind == 'short' else ''}), tags (10-15 strings, mix of language and English), "
            "topic (deity or story name in English), script_lines (array of short spoken sentences, each under 20 words)."
        )
    return [
        {"role": "system", "content": "You are a careful Hindu devotional content writer. You reply with strict JSON only."},
        {"role": "user", "content": user},
    ]


def _extract_json(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, flags=re.S)
        if m:
            return json.loads(m.group(0))
        raise


def _validate(channel: dict, kind: str, data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("not an object")
    title = str(data.get("title", "")).strip()
    desc = str(data.get("description", "")).strip()
    tags = data.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    tags = [str(t).strip().lstrip("#") for t in tags if str(t).strip()]
    if not title or not desc:
        raise ValueError("missing title/description")
    out = {"title": title[:100], "description": desc[:4900], "tags": fallback_bank._dedupe(tags + channel.get("default_tags", []))[:20],
           "topic": str(data.get("topic", "")).strip()[:80] or title[:40]}
    if channel["type"] == "music":
        style = str(data.get("visual_style", "")).lower()
        out["visual_style"] = style if style in {"flute", "bells", "om", "sitar", "veena", "shiva"} else "flute"
        out["hook_text"] = str(data.get("hook_text", out["topic"]))[:40]
        out["script_lines"] = []
    else:
        lines = data.get("script_lines") or data.get("script") or []
        if isinstance(lines, str):
            lines = re.split(r"(?<=[.!?।])\s+", lines)
        lines = [re.sub(r"\s+", " ", str(l)).strip() for l in lines if str(l).strip()]
        words = sum(len(l.split()) for l in lines)
        if words < (40 if kind == "short" else 200):
            raise ValueError(f"script too short ({words} words)")
        if channel["language"] == "te":
            telugu_chars = sum(len(TELUGU_RE.findall(l)) for l in lines)
            if telugu_chars < 0.5 * sum(len(l.replace(" ", "")) for l in lines):
                raise ValueError("script is not mostly Telugu script")
        out["script_lines"] = lines
        out["hook_text"] = lines[0]
    return out


def generate_content(channel: dict, kind: str, seed: str, avoid_topics=None, offline: bool = False) -> dict:
    avoid_topics = avoid_topics or []
    reason = "offline mode requested"
    if not offline:
        key, where = config.llm_api_key()
        url, model = config.llm_url_and_model()
        timeout = (config.pipeline_config().get("llm") or {}).get("timeout_seconds", 90)
        if not key:
            reason = "no FreeLLMAPI key found in shared/config/settings.json"
        else:
            # Local endpoint: bypass any HTTP(S)_PROXY env vars
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for attempt in range(3):
                req_body = {"model": model, "messages": _prompt(channel, kind, avoid_topics), "temperature": 0.8}
                if attempt == 0:
                    req_body["response_format"] = {"type": "json_object"}
                req = urllib.request.Request(url, data=json.dumps(req_body).encode(), method="POST", headers={
                    "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
                try:
                    with opener.open(req, timeout=timeout) as r:
                        payload = json.loads(r.read().decode("utf-8"))
                        routed = r.headers.get("x-routed-via", "")
                    text = payload["choices"][0]["message"]["content"]
                    data = _validate(channel, kind, _extract_json(text))
                    data.update({"source": "freellmapi",
                                 "source_detail": f"model={payload.get('model', model)} {routed}".strip()})
                    return data
                except urllib.error.HTTPError as e:
                    reason = f"FreeLLMAPI HTTP {e.code}"
                    if e.code in (401, 403):
                        reason += " (check the key in shared/config/settings.json)"
                        break
                except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                    reason = f"FreeLLMAPI unreachable: {getattr(e, 'reason', e)}"
                    break
                except Exception as e:  # bad JSON or validation failure: retry, then fall back
                    reason = f"FreeLLMAPI bad output: {type(e).__name__}: {str(e)[:160]}"
    if channel["type"] == "music":
        data = fallback_bank.music_content(channel, kind, seed)
    else:
        data = fallback_bank.voiceover_content(channel, kind, seed)
    data.update({"source": "fallback", "source_detail": reason})
    return data
