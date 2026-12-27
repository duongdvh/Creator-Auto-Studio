# Creator Auto Studio

[Tiếng Việt](README.md) · **English**

[![Windows CI](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml/badge.svg)](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A local-first short-video studio and multi-platform publishing planner for Windows.** Manage AI skills, preview prompts, edit scripts, render vertical videos using FFmpeg, protect BYOK credentials using Windows DPAPI, and prepare a quick-post kit for YouTube, Facebook and TikTok.

> V1.1 is an open-source skeleton under verification. AI generation uses a local mock; real AI calls, TTS/ASR, OAuth and social publishing APIs are not implemented. There is no auto-clicking, cookie bot, automated account login or real automated publishing. The software itself is free; users are responsible for third-party API fees when integrations are implemented, hosting, internet and asset costs.

## Contents

- [Features](#features)
- [System requirements](#system-requirements)
- [Installation and startup](#installation-and-startup)
- [Using the application](#using-the-application)
- [Data security and BYOK](#data-security-and-byok)
- [Windows VPS](#windows-vps)
- [Architecture](#architecture)
- [Testing and development](#testing-and-development)
- [Troubleshooting](#troubleshooting)
- [License and contribution](#license-and-contribution)

## Features

| Component | V1.1 implementation |
|---|---|
| Dashboard | Six pages: Overview, Studio, AI Skills, Schedule, Settings/BYOK, Logs |
| Skills engine | JSON import/export, create/edit/enable/disable/duplicate, choose 1–2 skills, historical snapshots |
| Prompt preview | Review a prompt and rough token estimate; editable mock script with no AI usage fee |
| Video pipeline | FFmpeg 720×1280 H.264/AAC MP4, local visuals/voice/music, SRT, intro/outro, fonts and border |
| Vault | Windows DPAPI current-user credential encryption; presence only, no secret GET endpoint |
| Scheduler | Shared server-local time, 0–15 minute jitter, persistent SQLite state, missed-job recovery |
| Hybrid flow | Manual Quick Kit; unimplemented API mode falls back to the kit instead of reporting fake success |
| Localization | Vietnamese and English via `i18n/*.json` |
| Continuous integration | Windows CI, DPAPI, FFmpeg, JS, Chromium UI and dependency audit |

Designed for individuals and small teams of 1–3 people who create content responsibly and share reviewed skills/presets, not a public or multi-tenant service. Each operator should have a private machine or trusted Windows environment.

## System requirements

| Component | Requirement |
|---|---|
| OS | Supported Windows 10/11 64-bit or Windows Server with a desktop |
| Python | 3.11+; recommended stable 3.12/3.13 with pip and venv |
| FFmpeg | Windows build supporting libx264, AAC, libass/subtitles; ffprobe recommended |
| Browser | Modern Edge, Chrome or Firefox |
| Hardware | Recommended 4 CPU cores, 8 GB RAM and several GB of SSD free for rendering; no mandatory GPU |
| Network | For initial installation and visiting social platforms; local mock/render needs no AI API |
| Node.js | Optional for developer-side JavaScript checks; not required to use the app |

## Installation and startup

### 1. Obtain the source code

Use **Code → Download ZIP** on this repository and extract the archive to a personal writable folder, or clone it using Git from PowerShell:

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
```

Open the extracted folder containing `start.bat`; do not run it from inside the ZIP viewer.

### 2. Install Python

Download a compatible stable installer from [Python for Windows](https://www.python.org/downloads/windows/). Install pip and venv, and enable PATH integration if offered. Reopen your terminal:

```powershell
py --version
python --version
python -m pip --version
```

You need at least one of `py` or `python`. If only `py` is available, try `py -3 -m pip --version`.

### 3. Install FFmpeg

Visit [FFmpeg Downloads](https://ffmpeg.org/download.html), choose a linked Windows build, and extract it. Add the `bin` directory containing `ffmpeg.exe` and `ffprobe.exe` to your Windows **user PATH** without removing other entries. Reopen your terminal:

```powershell
ffmpeg -version
ffmpeg -filters | findstr /I subtitles
ffmpeg -encoders | findstr /I libx264
ffprobe -version
```

If FFmpeg is missing, Studio, skills and mock drafts still work, but video rendering is disabled.

### 4. Start the application

Double-click `start.bat`, or use:

```powershell
.\start.bat
```

The launcher creates a project-local virtual environment, installs missing dependencies, and opens the dashboard. Visit **http://127.0.0.1:8765**. No external database, Docker or Node.js runtime is needed.

Manual alternative:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Replace `py -3` with `python` if necessary. Add `--no-browser` when starting without automatically opening a tab. Keep the console open while schedules are running; press Ctrl+C to stop the server. Closing only the browser tab does not stop the server. Run a single application instance on port 8765.

## Using the application

### A. Manage skills

Open **AI Skills**. Two example bundles are provided:

- `hoat-hinh-ke-chuyen`: short animated storytelling with original characters.
- `gioi-thieu-cong-cu`: tool introduction with verifiable examples and limitations.

Each skill consists of `SKILL.md` and `meta.json`. Create a new skill using a lowercase/hyphenated ID, edit the Markdown, enable or disable it, duplicate it, and test the resulting prompt. Export JSON to share and import using a new ID; existing IDs are not overwritten automatically. Never place keys, cookies, tokens or private information in a skill.

### B. Create your first short video

1. Open Studio, enter a video idea, choose 1–2 enabled skills and preview the prompt.
2. Review the prompt and approximate token count; create a mock draft. No external model is called.
3. Edit the script, caption and hashtags; verify any factual claims.
4. Open Settings and copy assets you own or are licensed to use into the local assets folder.
5. Refresh assets in Studio, choose an image/clip, optional voice/music, duration (5–120 seconds), font, border and intro/outro, then click Render.
6. Review the resulting video/subtitles and download the Quick Kit.

The ZIP includes `video.mp4`, `captions.srt`, `script.txt`, `caption.txt`, `hashtags.txt`, `UPLOAD_LINKS.txt` and `README.txt`.

Without a visual asset, the renderer uses a solid background. Without audio, it produces silent audio. Source-clip audio is not automatically used. SRT timing is a simple text-based estimate, not speech recognition or forced alignment. Render only one job at a time. Intro/outro add 2 seconds each.

### C. Schedule at 07:00

- Prepare the video and review your rights to all assets the evening before.
- In Settings, set a default 07:00 slot, jitter from 0 to 15 minutes, Quick mode and optional channel labels.
- In Schedule, choose a rendered job, future server-local date/time and platforms, then create a batch.
- When due, a schedule moves from pending to ready. Download the kit and visit the official upload page. The optional browser-opening setting opens only the page; it never clicks or submits.
- Manually confirm the correct account, content, privacy level and any necessary disclosure; upload and check the actual post before marking it posted.
- If the server was offline or the pack is missing, review what actually happened, restore files when needed, and requeue missed items at a future time. The application never floods platforms with missed posts.
- Jitter spreads workload; it is not an evasion or spam-prevention guarantee.

| State | Meaning |
|---|---|
| pending | Waiting for due time |
| ready | Quick Kit ready, **not posted** |
| missed | Due time missed or artifacts unavailable |
| posted | Manually confirmed by the user; no provider verification |
| cancelled | Cancelled |

A video job has one batch; the content becomes immutable once scheduled, to prevent accidental duplicate/change. Create a new job when editing a scheduled video is necessary. Active ready/pending/missed items are prioritized. Detailed Vietnamese workflow: [USER_GUIDE.md](USER_GUIDE.md).

## Data security and BYOK

By default, runtime data stays outside the source repository:

```text
%LOCALAPPDATA%\CreatorAutoStudio\
├── studio.sqlite3   # Jobs, prompt text, schedules, logs, settings (not encrypted)
├── vault/           # *.dpapi encrypted using the current Windows user
├── assets/          # User-supplied images, clips, audio and fonts
├── renders/         # MP4, SRT, captions and ZIP packages
└── skills/          # The local editable skill library
```

Never commit real API keys, OAuth tokens, passwords, cookies, runtime database, private assets or rendered videos. `.gitignore` is defense-in-depth, not a security boundary. Protect your Windows account, data directory and backups. DPAPI does not protect non-vault data or against malicious processes running under your Windows account.

BYOK means Bring Your Own Key. In Settings, choose a provider and save the credential; the app displays only presence. This skeleton does **not** use saved credentials to make external requests. You do not need real credentials to test it. Save only official API keys or authorized OAuth tokens, never social account passwords, cookies or MFA codes.

The vault is tied to the Windows account and usually to the machine. Enter new credentials when changing machines/users; revoke leaked credentials through the official provider immediately.

Preset export includes only language, default time and jitter. Skill exports contain metadata and Markdown, which must be reviewed before sharing. Never share vault or database files. Stop the app before making a database backup and protect backups with appropriate encryption/access controls.

## Windows VPS

1. Use a supported and updated Windows installation, a dedicated non-admin account, firewall protection and MFA/private VPN or gateway where supported.
2. Do not change the bind address from `127.0.0.1`. Never expose inbound port 8765 or use a public reverse proxy. This single-user dashboard has no multi-user authentication.
3. Access the VPS using a restricted private VPN/RD Gateway or appropriately controlled Tailscale connection. Do not expose RDP directly to the public internet.
4. Install Python/FFmpeg, start the app in that Windows session, and inspect its listener:

```powershell
Get-NetTCPConnection -LocalPort 8765 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

Expect only `127.0.0.1`. If a private OpenSSH server is already properly configured, an example local forwarding command is:

```powershell
ssh -N -L 127.0.0.1:8765:127.0.0.1:8765 USER@PRIVATE_VPS_HOST
```

Replace the placeholders with your own system's values; verify the SSH host key and do not expose the forwarded port. Open the dashboard using localhost:8765 on your client. Keep the server running and configure the server timezone correctly; offline overdue schedules become missed. See [USER_GUIDE.md](USER_GUIDE.md) for Task Scheduler and VPS details.

## Architecture

```text
Browser -> Flask / Waitress (127.0.0.1:8765)
           ├── SQLite: jobs, schedules, settings, logs
           ├── Skills Engine: Markdown and JSON
           ├── DPAPI Vault: Windows current-user scope
           ├── FFmpeg: local media processing and ZIP
           └── Scheduler: Quick Kit + official API stubs
```

| Path | Responsibility |
|---|---|
| `backend/app.py` | HTTP API, validation and loopback server |
| `backend/storage.py` | Persistent SQLite state |
| `backend/skills_engine.py` | Skill management, prompt preview, snapshots |
| `backend/vault.py` | Windows DPAPI encryption |
| `backend/video_pipeline.py` | Local render, subtitles, ZIP |
| `backend/scheduler.py` | Schedule, jitter, missed jobs, transition rules |
| `backend/providers.py` | Local AI mock and official API extension points |
| `backend/logger.py` | Bounded local audit/event log |
| `frontend/` | Plain HTML/CSS/JS |
| `i18n/` | Vietnamese/English dictionaries |
| `skills/` | Two skill bundles |
| `tests/` | Unit/integration, static checks, browser smoke |
| `.github/workflows/` | Windows continuous integration |
| `API_INTEGRATION.md` | Stub contracts and integration roadmap |

The optional `CREATOR_STUDIO_DATA` environment variable may point to a dedicated private data folder for a separate test environment. Do not point it at a shared directory or source repository.

## Testing and development

After installing dependencies:

```powershell
.\test.bat
```

Equivalent commands:

```powershell
.\.venv\Scripts\python.exe -m compileall -q backend tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check frontend/app.js
node tests/static_check.mjs
```

Test fixtures use temporary directories and fake data. There are no AI or social API requests. FFmpeg/ffprobe must be installed for render tests and Windows is required for DPAPI. A skipped test is not a pass for that capability.

For real Chromium smoke testing and dependency audits (developer-only), **stop any real Creator Auto Studio instance on port 8765 first**:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_smoke.py
.\.venv\Scripts\python.exe -m pip_audit -r requirements.txt
```

[GitHub Actions](https://github.com/duongdvh/Creator-Auto-Studio/actions) runs on pushes and pull requests to main. Check the real workflow logs/badge and [TEST_REPORT.md](TEST_REPORT.md) for verification scope. Do not treat unexecuted checks as successful.

## Troubleshooting

| Symptom | Recommended action |
|---|---|
| Python or py command not found | Install Python from the official website, verify PATH and reopen terminal |
| pip/venv failure | Check network and writable extraction location; use the project-local venv |
| Port 8765 occupied | Identify the listener and stop only your own existing app instance |
| Invalid Host or local token | Use the exact loopback URL; reload after server restart |
| FFmpeg missing | Verify PATH in the console running the app; restart the launcher |
| Render failure | Test a five-second solid background, check libass/libx264 and asset/font formats; inspect Logs |
| Vietnamese subtitles misaligned | Use a font with Vietnamese glyphs and manually adjust timing if needed |
| DPAPI storage error | Use the original Windows user; there is no plaintext fallback |
| Missed schedules | Check server time, ensure server running, restore missing pack and requeue manually |
| API mode falls back to Quick | Expected in V1.1; the actual publisher is not implemented |

## Roadmap and platform compliance

The current version supports local mocks and manual Quick Kits. Real integrations require approved application access, OAuth/refresh tokens, user consent, appropriate platform scopes, quota management, confirmed provider status and explicit cost controls. See [API_INTEGRATION.md](API_INTEGRATION.md) and official [YouTube](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [Meta](https://developers.facebook.com/) and [TikTok](https://developers.tiktok.com/docs/en/content-posting-api-overview) developer resources.

Do not use cookie bots, RPA, fabricated engagement, account/key rotation or proxy tricks to evade restrictions. No software can guarantee monetization or prevent account enforcement. If restricted, stop posting and follow the platform's official resolution process.

## License and contribution

- [MIT License](LICENSE). Copyright (c) 2026 Creator Auto Studio Contributors. Additional informational notice covers BYOK costs and platform responsibility, without modifying MIT permissions or conditions.
- Report ordinary bugs through GitHub Issues using fake data and reproducible steps. For security concerns, follow [SECURITY.md](SECURITY.md).
- Fork the project, use a focused feature branch and submit a Pull Request. Run the checks before submission. Never include real credentials or personal data.
- See [CHANGELOG.md](CHANGELOG.md) for the V1.1 changes.

**Repository maintainer:** [duongdvh](https://github.com/duongdvh).

