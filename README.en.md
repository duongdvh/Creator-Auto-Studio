<p align="right"><a href="./README.md"><img alt="Tiếng Việt" src="https://img.shields.io/badge/VN-Ti%E1%BA%BFng%20Vi%E1%BB%87t-138c78?style=for-the-badge"></a> <a href="./README.en.md"><img alt="English" src="https://img.shields.io/badge/EN-English-355d91?style=for-the-badge"></a></p>

# Creator Auto Studio
<p align="center"><strong>Windows studio for video rendering, AI skills and publishing workflows.</strong></p>
<p align="center">[Open application / release](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest) · [GitHub](https://github.com/duongdvh/Creator-Auto-Studio)</p>
<p align="center"><img src="docs/images/creator-release.jpg" width="880" alt="Creator Auto Studio"></p>
<p align="center"><sub>GitHub Releases image, not an app interface screenshot.</sub></p>

| Highlight | Details |
|---|---|
| 01 | Offline FFmpeg |
| 02 | AI skills and BYOK |
| 03 | Windows EXE releases |

---


[Tiếng Việt](README.md) · **English**

[![Windows CI](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml/badge.svg)](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml) [![MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A Windows local-first short-video studio, AI skill workspace, renderer and multi-platform publishing planner. V1.3 integrates FFmpeg for offline rendering and retains real BYOK API adapters. The app itself is free.


![Screenshot of the Creator Auto Studio 1.3.0 GitHub Releases page](docs/images/creator-release.jpg)

*This is a screenshot of the releases page, not the app interface.* The application runs on Windows; no public browser demo was verified. The release bundles FFmpeg. Live AI and publishing require appropriate accounts, configuration and confirmation; a local sample mode is available.

[Choose a release](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest) · [API integration and limits](API_INTEGRATION.md)

## Quick start: download EXE

**[Download Creator-Auto-Studio.exe from Releases](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest)** · [Bilingual EXE guide](QUICK_START_EXE.md)

Windows 10/11 x64; no Python, Git, Node or administrator required. Double-click the EXE; keep its console open and visit http://127.0.0.1:8765. FFmpeg/FFprobe are now included in the EXE; no separate installation, PATH change or internet is needed for offline rendering. Releases are published only after the build and verification workflow passes. The executable is unsigned; verify SHA256SUMS.txt against the official release and do not disable Windows security.

## Features

| Component | Details |
|---|---|
| Dashboard | Jobs, upcoming/ready schedules, health and event logs |
| Skills | Two example bundles: storytelling and tool introduction; create, edit, duplicate, enable, import/export and snapshots |
| AI | Free local example or optional OpenAI, Gemini, Claude JSON drafts with prompt review |
| Audio | Gemini speech generation (WAV), OpenAI transcription of selected audio ≤25 MB |
| Video | FFmpeg 720x1280 H.264/AAC, owned visuals/audio, intro/outro, subtitles, fonts, border and Quick Kit ZIP |
| Vault | Current-user Windows DPAPI credential encryption; presence only |
| Scheduler | Persistent SQLite, shared time, 0–15 minute jitter, missed/requeue, quick or API review |
| Official upload | YouTube private and desktop OAuth; Facebook Page Reels (public after confirmation); TikTok draft inbox and status |
| Desktop/CI | Portable x64 EXE and SHA-256, unit/contract/render tests, Chromium smoke and security audit |
| Localization | Vietnamese/English via i18n |

No unattended public publication, password/cookie automation, RPA, engagement manipulation or restriction evasion. Provider approval, quotas and account outcomes are not guaranteed. Real API requests may incur charges and require user-owned approved credentials. CI uses fixture provider responses; no real posts or billed AI calls.

## Source setup

Skip this section if using the EXE. For developers: Windows x64, Python 3.11+ (3.12 tested in CI), pip/venv, modern browser, FFmpeg supporting libx264, AAC and libass, ffprobe recommended; Node.js optional JS validation. Recommended 4 CPU cores, 8 GB RAM and several GB SSD space.

1. Install [Python for Windows](https://www.python.org/downloads/windows/) with pip/venv and PATH.
2. Clone or extract repository ZIP to a writable user folder.

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
.\start.bat
```

The batch launcher creates a project-local virtual environment, installs dependencies and opens the loopback dashboard. If FFmpeg is absent, download via Settings or the [official FFmpeg downloads page](https://ffmpeg.org/download.html), add its bin directory to User PATH. Check `ffmpeg -version`, `ffmpeg -filters | findstr subtitles`, and `ffmpeg -encoders | findstr libx264`.

Manual startup:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Use python instead of py if necessary, and --no-browser for headless startup. No external database, Docker or Node runtime needed. Back up V1.1 data before upgrading; the schedule schema migrates at startup.

## Create a short video and schedule 07:00

1. Manage skills from AI Skills; each consists of SKILL.md and meta.json. Import new IDs, export only reviewed non-sensitive skill contents. Existing jobs retain historical snapshots.
2. In Studio, enter an idea, select one or two skills and preview. Choose the free offline mode or a real provider/model, then explicitly consent to sending a prompt and possible charges.
3. Review factual claims and edit the script, caption and hashtags. Gemini TTS can generate a WAV from up to 4,000 characters; disclose synthetic narration. OpenAI ASR transcribes a selected local recording; review before saving.
4. Copy owned/licensed assets into the folder shown in Settings and refresh. Choose image/clip, voice/music, duration 5–120 seconds, optional intro/outro (2 seconds each), font and border. No visual uses a solid background; no audio uses silence. Subtitle timing is text-estimated, not forced alignment.
5. Render, preview and export the Quick Kit ZIP with MP4, SRT, script, caption, hashtags and uploading links.
6. Set 07:00 and maximum jitter 0–15 minutes, per-channel Quick Kit or API mode. Create a future schedule batch. Keep the app running to reach ready at its due time.
7. At Ready, use manual Quick Kit or choose reviewed API upload. Verify actual account name/ID and content rights, then confirm private YouTube upload (with audience), public Facebook Page Reel, or TikTok inbox draft. Check remote status or official dashboard. No blind retries of ambiguous requests.

| State | Meaning |
|---|---|
| pending | Waiting for due time |
| ready | Ready, not posted |
| missed | Offline/overdue/missing artifacts; restore and requeue |
| uploading / processing | Transfer or provider processing |
| uploaded | Private video or draft; not confirmed public |
| posted | Provider confirms publication or user manually confirms (see note) |
| unknown / failed | Reconcile in official dashboard; never blindly retry |
| cancelled | Cancelled |

## BYOK and platform setup

Read [API_INTEGRATION.md](API_INTEGRATION.md) for provider instructions, scopes, official documentation and live acceptance tests. Save keys only in Settings. Establish separate provider budgets and choose compatible model IDs. YouTube: bring a Desktop OAuth client JSON from your own Google Cloud project, connect in the browser, save/refresh encrypted credentials. Facebook Page and TikTok: obtain app-approved OAuth access tokens externally, then store the authorized tokens; renew manually when expired. Do not supply passwords, cookies, MFA or credentials to repository maintainers.

## Data security and Windows VPS

`%LOCALAPPDATA%\CreatorAutoStudio`:

- `studio.sqlite3`
- `vault/*.dpapi`
- `assets/`, `renders/`, `skills/`, `tools/`

Only vault entries are encrypted by DPAPI; the database, media and skills are local but not encrypted by default. Use a private Windows account, protect backups and stop before backing up. Never share or commit runtime data, credentials, OAuth client JSON or videos. Presets export language, default time and jitter only. DPAPI is not protection against malware under the same Windows account.

Use a supported Windows VPS with desktop, dedicated non-admin account, firewall, private VPN/RD Gateway and MFA where available. The app binds only 127.0.0.1:8765 and is not a multi-user web service. Do not expose localhost, RDP or a public reverse proxy. Use a secure private session; validate the listener:

```powershell
Get-NetTCPConnection -LocalPort 8765 -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess
```

Closing the browser alone does not stop the scheduler; use Ctrl+C or close its console. Offline overdue schedules are missed rather than sent automatically. Consult the [Vietnamese user guide](USER_GUIDE.md) for detailed operation.

## Architecture and development

- desktop.py — PyInstaller entrypoint; backend/app.py — Flask/Waitress local server and input validation.
- backend/remote.py — AI/audio HTTPS requests; oauth.py — Google PKCE and refresh; publishing.py — platform adapters.
- backend/storage.py — SQLite/migrations; scheduler.py — time and state transitions; vault.py — current-user DPAPI.
- backend/video_pipeline.py — local FFmpeg render; ffmpeg_setup.py — pinned checksum download.
- frontend/, i18n/, skills/ — plain UI, dictionaries and data-only skills.
- tests/ — unit/contract/integration, source and packaged EXE Chromium smoke.
- .github/workflows/windows-ci.yml — tests, audit, build, artifact, checksum and release.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node tests/static_check.mjs
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_smoke.py
```

Stop any real app already using port 8765 before smoke testing. The workflow validates source and EXE, real FFmpeg/DPAPI, simulated providers and local OAuth state/PKCE. Check [TEST_REPORT.md](TEST_REPORT.md) and [GitHub Actions](https://github.com/duongdvh/Creator-Auto-Studio/actions) for actual results; live authorized provider accounts must be tested separately. To build on Windows with MSVC Build Tools, Git and requirements-build installed, set RUNNER_TEMP to a writable temporary location, run the pinned source build, and then package:

```powershell
pwsh -File scripts/build_ffmpeg.ps1
python -m PyInstaller --onefile --name Creator-Auto-Studio --add-data "frontend:frontend" --add-data "i18n:i18n" --add-data "skills:skills" --add-data "LICENSE:." --add-data "vendor/ffmpeg:ffmpeg" --collect-data certifi desktop.py
```

## Troubleshooting

| Symptom | Action |
|---|---|
| No browser | Keep console open, wait for first extraction, open localhost manually; verify checksum |
| Port in use | Stop only your own existing app instance |
| FFmpeg unavailable | EXE: re-download official v1.3+ and verify its hash. Source mode: use Settings download or install a compatible build. |
| API 401/403/429 | Verify authorization, model, scopes, billing, quota and platform approval |
| Unknown upload | Check saved ID or official account dashboard; do not blindly resend |
| DPAPI error | Use original Windows user; no plaintext fallback |
| Render or subtitle error | Try 5-second plain background, compatible font, check logs |
| Missed schedule | Verify clock, restore artifacts and requeue later |

## Author

[@hackato-duongdvh](https://github.com/hackato-duongdvh)

## License and contributing

[MIT License](LICENSE), copyright 2026 Creator Auto Studio Contributors. Users are responsible for BYOK charges and platform terms. Separate GPL FFmpeg/FFprobe executables are bundled; corresponding source and licenses are supplied with the release. See [THIRD_PARTY.md](THIRD_PARTY.md). Dependencies retain their respective licenses. See [SECURITY.md](SECURITY.md), [CHANGELOG.md](CHANGELOG.md). Report bugs using fake data and reproducible steps; never post secrets. Maintainer: [duongdvh](https://github.com/duongdvh).



## Naming and commit conventions

These notes describe the current structure and suggest a consistent approach for new changes; existing file names and history are not automatically renamed or rewritten.

### Naming

- Keep the existing `desktop.py`, `backend/`, `frontend/`, `i18n/`, and `tests/` structure. Prefer Python `snake_case` for modules/functions/variables and `PascalCase` for classes; use `camelCase` in JavaScript and kebab-case for new HTML IDs/CSS classes.
- Prefer descriptive names for new files and folders; use lowercase kebab-case where appropriate, without overriding framework conventions or existing Python/module names. Paths are case-sensitive; update references if a rename is necessary.
- New branch names may describe their purpose, e.g. `feat/short-description` or `fix/short-description`; keep the existing default branch.

### Commits

Some existing commits use Conventional Commits prefixes. For new work, prefer `type: short description`, e.g. `feat: add image preview`, `fix: handle empty state`, `docs: clarify setup`. Do not rewrite existing history.

- Keep each commit focused; inspect `git status`, `git diff`, and `git diff --cached`, then run the checks relevant to the change.
- Never commit secrets, real `.env` files, private data, or unnecessary generated files. Check third-party licenses and retain required notices and attribution.
- Add a `Co-authored-by: Name <email>` trailer only for a real consenting co-author; do not rewrite shared history. On GitHub use **Commit changes…**, or stage specific files and use `git commit -m "Describe the change"`.

