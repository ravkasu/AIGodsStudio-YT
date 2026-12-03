# AIGodsStudio 3-channel YouTube pipeline

Three channels, true 4K, a strict manual approval gate, and no automatic uploads.

| Channel | Content | Voice |
|---|---|---|
| `channel_en_voiceover` | English Hindu devotional stories + music bed | edge-tts `en-IN-PrabhatNeural` |
| `channel_te_voiceover` | Telugu devotional stories + music bed, Telugu captions shaped with Pillow + libraqm | edge-tts `te-IN-MohanNeural` |
| `channel_music_trending` | Devotional/trending instrumental music with visualisers (wave, bars, polar scope) | none |

Shorts are 2160x3840 and long videos are 3840x2160, both at 30 fps in H.264 with AAC at 320k. The default is 4 Shorts and 1 long video per channel per day, at Asia/Kolkata slots set in `shared/config/pipeline_config.json`.

## Install (macOS, one command)

Put `aigods_yt_pipeline.zip` in `~/Downloads`, then run:

```bash
cd ~/Downloads && unzip -oq aigods_yt_pipeline.zip && bash aigods_yt_pipeline/install_macos.sh --yes --test
```

The installer runs these steps in order:

1. Backs up `shared/config/settings.json`, `shared/config/oauth/`, `channels/*/music/`, `channels/*/assets/` and loose channel files to `_backups/backup_<timestamp>/`. It also keeps a copy of the old code there.
2. Lists, then deletes, the old `shared/scripts/`, `scripts/`, root `*.py` and `*.sh` files, `queue/pending_approval/*`, `queue/approved/*` and any dry-run folders. It never touches `studio/`, `queue/uploaded/`, settings, OAuth, music or assets. Run it without `--yes` to confirm before anything is deleted.
3. Installs `shared/scripts/pipeline.py`, the `shared/scripts/aigods/` package, the Noto fonts and `pipeline_config.json`.
4. Restores the backed-up files.
5. Checks dependencies: FFmpeg, `edge-tts`, Pillow with raqm (`features.check('raqm')`) and `google-api-python-client`. If raqm is missing it runs `brew install fribidi libraqm`. Pass `--no-brew` to skip that.
6. Runs `pipeline.py doctor`.
7. With `--test`, renders one Telugu 4K Short and runs `review`.

## Daily use (run from the project folder)

```bash
cd ~/Desktop/claude-projects/AIGodsStudio-new-YT-channel
PY=/usr/local/bin/python3

$PY shared/scripts/pipeline.py generate --channel channel_te_voiceover --shorts 1 --long 0   # test
$PY shared/scripts/pipeline.py generate --channel all --shorts 4 --long 1                    # full day
$PY shared/scripts/pipeline.py generate --channel channel_en_voiceover --date 2026-12-05 --dry-run  # text plan only
$PY shared/scripts/pipeline.py review              # add -v for script/description, --open to play the videos
$PY shared/scripts/pipeline.py approve <item_id>   # or: approve --all --channel channel_te_voiceover
$PY shared/scripts/pipeline.py reject <item_id>
$PY shared/scripts/pipeline.py upload-approved     # DRY RUN: shows what would upload
$PY shared/scripts/pipeline.py upload-approved --yes   # uploads approved items as private with publishAt
$PY shared/scripts/pipeline.py doctor
```

Each item lives in `queue/pending_approval/<channel>/<item_id>/`. It holds `video.mp4`, `manifest.json` (with `approval_status: "pending_approval"`), `captions.srt`, `background.png` and, for long videos, `thumbnail.jpg`. Approving moves it to `queue/approved/`, and uploading moves it to `queue/uploaded/` with the YouTube id.

## Text: FreeLLMAPI with an offline fallback

* The pipeline POSTs to `http://127.0.0.1:31415/v1/chat/completions` with model `auto` and `Authorization: Bearer <key>`.
* The key is read from `shared/config/settings.json`. It is found automatically under `freellmapi.api_key`, `llm.api_key`, `api_key` and similar names. If your field has an unusual name, set `llm.settings_key_path` in `pipeline_config.json`, for example `"providers.freellm.key"`. The key is never printed or written anywhere else.
* If FreeLLMAPI is down, rejects the key, or returns bad JSON (or non-Telugu text for the Telugu channel), the built-in fallback bank is used, so generation never fails.
* The manifest records `"Source": "freellmapi"` or `"Source": "fallback"`, plus the reason in `content_source_detail`.

## Audio

* **Voice:** each script line is synthesised separately with edge-tts, so caption timing is exact. If edge-tts fails, the pipeline tries macOS `say` (only when a voice exists for the language). Otherwise it uses timed silence, which shows as `tts_source: fallback-silent` with a warning in `review`. `approve` refuses those items unless you pass `--force`.
* **Music:** drop licensed tracks (mp3/wav/m4a/flac) into `channels/<channel_id>/music/`. They are concatenated, looped and loudness-normalised, then faded in and out to the exact length. Under a voice they are ducked with sidechain compression. If the folder is empty, a synthesised tanpura-style drone with a pentatonic melody is used, recorded as `music_source: synth`.
* **Sync:** audio and video are cut to the same duration. Each render is checked with ffprobe for resolution and audio/video duration (within 0.15 s), and the result is stored in `manifest.verify`.

## Visuals

Put your own images in `channels/<channel_id>/assets/backgrounds/`. They are cover-cropped to 4K with a slow drift. When the folder is empty, a mandala background is generated. Captions are Pillow PNG frames that use the RAQM layout, so Telugu conjuncts render correctly. The encoder is `h264_videotoolbox` on Mac (fast), with libx264 as the fallback. You can change this in `pipeline_config.json` under `video.encoder`.

## YouTube upload (only after approval, only with `--yes`)

1. In Google Cloud Console, enable **YouTube Data API v3** and create an OAuth client of type **Desktop app**. Download its JSON to `shared/config/oauth/client_secret.json`. One client is enough for all channels, or you can put a separate one in each channel folder.
2. The first `upload-approved --yes` for a channel opens a browser. Sign in as that channel's brand account. The token is saved to `shared/config/oauth/<channel_id>/token.json`, so each channel has its own token.
3. Optional: set `expected_youtube_channel_id` for each channel in `pipeline_config.json`. The upload then refuses if a token belongs to the wrong channel.
4. Videos are uploaded with `privacyStatus: private` and `publishAt` set to the IST slot converted to UTC. Items whose slot is already in the past are skipped. Use `--reschedule` to move them to the next free slot.

Note: unverified Google Cloud API projects can only upload private videos, and those stay private even with `publishAt`. Complete Google's API audit before relying on scheduled publishing.
