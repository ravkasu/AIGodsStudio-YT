"""Paths, config loading and secret lookup. Secrets are never printed or written."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# shared/scripts/aigods/config.py -> project root is 3 levels up
ROOT = Path(os.environ.get("AIGODS_ROOT") or Path(__file__).resolve().parents[3]).resolve()
SHARED = ROOT / "shared"
CONFIG_DIR = SHARED / "config"
SETTINGS_PATH = CONFIG_DIR / "settings.json"
PIPELINE_CONFIG_PATH = CONFIG_DIR / "pipeline_config.json"
OAUTH_DIR = CONFIG_DIR / "oauth"
FONTS_DIR = SHARED / "assets" / "fonts"
CHANNELS_DIR = ROOT / "channels"
QUEUE = ROOT / "queue"
PENDING = QUEUE / "pending_approval"
APPROVED = QUEUE / "approved"
UPLOADED = QUEUE / "uploaded"
REJECTED = QUEUE / "rejected"
DRY_RUN = QUEUE / "dry_run"
LOGS = ROOT / "logs"

CHANNEL_IDS = ["channel_en_voiceover", "channel_te_voiceover", "channel_music_trending"]


def load_json(path: Path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as e:
        print(f"[warn] {path} is not valid JSON: {e}", file=sys.stderr)
        return default


def pipeline_config() -> dict:
    cfg = load_json(PIPELINE_CONFIG_PATH)
    if not cfg:
        raise SystemExit(f"Missing pipeline config: {PIPELINE_CONFIG_PATH}")
    return cfg


def channel_config(channel_id: str) -> dict:
    cfg = pipeline_config()
    if channel_id not in cfg["channels"]:
        raise SystemExit(f"Unknown channel '{channel_id}'. Known: {', '.join(cfg['channels'])}")
    ch = dict(cfg["channels"][channel_id])
    ch["id"] = channel_id
    return ch


def settings() -> dict:
    return load_json(SETTINGS_PATH, default={}) or {}


def _get_dotted(d, dotted):
    cur = d
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


_CANDIDATE_PATHS = [
    "freellmapi.api_key", "freellmapi.key", "freellmapi.token",
    "FreeLLMAPI.api_key", "FreeLLMAPI.key",
    "free_llm_api.api_key", "free_llm_api.key",
    "llm.api_key", "llm.key", "llm.token",
    "freellmapi_api_key", "freellmapi_key", "FREELLMAPI_KEY", "FREELLMAPI_API_KEY",
    "llm_api_key", "api_key", "apiKey", "key",
]


def _search_key(obj, path=()):
    """Recursive fallback: any string value under a key containing key/token,
    preferring ones whose path mentions llm, or whose value looks like a FreeLLMAPI key."""
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = path + (str(k),)
            if isinstance(v, str) and v and any(t in str(k).lower() for t in ("key", "token")):
                score = 0
                joined = ".".join(p).lower()
                if v.startswith("freellmapi-"):
                    score += 10
                if "llm" in joined:
                    score += 5
                if "youtube" in joined or "oauth" in joined or "google" in joined:
                    score -= 10
                hits.append((score, v))
            elif isinstance(v, (dict, list)):
                hits.extend(_search_key(v, p))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(_search_key(v, path + (str(i),)))
    return hits


def llm_api_key() -> tuple[str | None, str]:
    """Return (key, where_found). Order: env FREELLMAPI_KEY, configured dotted path,
    common names, recursive search in settings.json."""
    env = os.environ.get("FREELLMAPI_KEY")
    if env:
        return env, "env:FREELLMAPI_KEY"
    s = settings()
    custom = (pipeline_config().get("llm") or {}).get("settings_key_path") or ""
    paths = ([custom] if custom else []) + _CANDIDATE_PATHS
    for p in paths:
        v = _get_dotted(s, p)
        if isinstance(v, str) and v.strip():
            return v.strip(), f"settings.json:{p}"
    hits = sorted(_search_key(s), key=lambda x: -x[0])
    if hits and hits[0][0] > 0:
        return hits[0][1].strip(), "settings.json:(auto-detected)"
    return None, "not found"


def llm_url_and_model() -> tuple[str, str]:
    llm = pipeline_config().get("llm") or {}
    s = settings()
    url = llm.get("url") or "http://127.0.0.1:31415/v1/chat/completions"
    model = llm.get("model") or None
    for p in ("freellmapi.model", "llm.model"):
        v = _get_dotted(s, p)
        if not model and isinstance(v, str) and v:
            model = v
    return url, model or "auto"


def mask(secret: str | None) -> str:
    if not secret:
        return "(none)"
    return secret[:10] + "…" + f"({len(secret)} chars)"


def oauth_paths(channel_id: str) -> dict:
    d = OAUTH_DIR / channel_id
    client = d / "client_secret.json"
    if not client.exists():
        client = OAUTH_DIR / "client_secret.json"  # one shared Google Cloud OAuth client is fine
    return {"dir": d, "client_secret": client, "token": d / "token.json"}


def music_dir(channel_id: str) -> Path:
    return CHANNELS_DIR / channel_id / "music"


def assets_dir(channel_id: str) -> Path:
    return CHANNELS_DIR / channel_id / "assets"


def ensure_layout():
    for p in [PENDING, APPROVED, UPLOADED, REJECTED, DRY_RUN, LOGS, OAUTH_DIR, FONTS_DIR]:
        p.mkdir(parents=True, exist_ok=True)
    for c in CHANNEL_IDS:
        for base in (PENDING, APPROVED, UPLOADED, REJECTED):
            (base / c).mkdir(parents=True, exist_ok=True)
        music_dir(c).mkdir(parents=True, exist_ok=True)
        (assets_dir(c) / "backgrounds").mkdir(parents=True, exist_ok=True)
        (OAUTH_DIR / c).mkdir(parents=True, exist_ok=True)
