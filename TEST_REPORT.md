# TEST_REPORT — Creator Auto Studio

## V1.3.0 release gate

The updated workflow builds FFmpeg/FFprobe from pinned source, runs all source
and Chromium integration tests, builds the standalone EXE, runs Chromium with
a restricted child PATH, then uses an independent fresh Windows runner to
verify the EXE hash, launch without Python/FFmpeg on PATH, generate a mock draft,
render MP4, inspect the quick-post ZIP and confirm no separate FFmpeg download.
Only successful gates permit the v1.3.0 release. See the actual run in [Actions](https://github.com/duongdvh/Creator-Auto-Studio/actions).
A fresh hosted VM with restricted PATH is not a physical consumer Windows installation.
Live paid APIs and live social account posting are not exercised.


## Actual V1.3.0 release results — PASS (2026-12-27)

- Tested and released commit: `fea2e5629799ae01d612f3390ed9bb03e50c1cf3`.
- [GitHub Actions run 52103234448](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52103234448): all three jobs completed successfully: [windows](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52103234448/job/161108875792), [clean-windows](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52103234448/job/161116674219), and [release](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52103234448/job/161116761239).
- [Published GitHub Release v1.3.0](https://github.com/duongdvh/Creator-Auto-Studio/releases/tag/v1.3.0), release ID `499506648`, published 2026-12-27 at 12:04:25 UTC (19:04:25 ICT); GitHub's public release API confirmed `draft=false`, `prerelease=false`, target commit matching the tested commit, and all five assets in `uploaded` state.

| Check | Observed result |
|---|---|
| Pinned native FFmpeg build and corresponding-source archive | PASS; FFmpeg and FFprobe 9.1 built successfully; subtitles filter and libx264 encoder verified; source archive and notices collected |
| Python compile and frontend/static localization checks | PASS; 96 unique DOM IDs, 194 matching translation keys, 2 skills, loopback config, license and 7 guide sections |
| Unit, provider-contract and integration tests | 25 collected: 24 passed; 1 deliberately skipped (`test_non_windows_vault_fails_closed`, non-Windows-only); 6.351 seconds |
| DPAPI, OAuth/consent fixtures, scheduling/deduplication, real FFmpeg mixing/render and ZIP | PASS; bundled FFmpeg priority and missing-binary fail-closed also passed |
| Source browser smoke (Chromium) | PASS; real loopback server, UI, mock draft, FFmpeg render, ZIP download, schedule, language toggle |
| Runtime Python dependency audit | PASS; no known vulnerabilities reported by the audit at run time |
| PyInstaller Windows x64 standalone portable EXE | PASS; 38,618,405 bytes (36.83 MiB) |
| Packaged EXE browser smoke (isolated PATH) | PASS; same real server/UI/mock draft/render/ZIP/schedule/language flow |
| Independent Windows smoke and EXE checksum | PASS; downloaded build artifact digest verified, EXE SHA-256 matched manifest; fresh isolated Windows runner, EXE only, no Python/FFmpeg on PATH, bundled FFmpeg, offline mock draft, MP4 and ZIP |
| Release upload | PASS; GitHub release created only after preceding gates; EXE, corresponding-source archive, `THIRD_PARTY.md`, `QUICK_START_EXE.md`, and `SHA256SUMS.txt` all uploaded |

### Published release assets (GitHub API metadata)

| Asset | Bytes | SHA-256 (GitHub release asset digest) |
|---|---:|---|
| [Creator-Auto-Studio.exe](https://github.com/duongdvh/Creator-Auto-Studio/releases/download/v1.3.0/Creator-Auto-Studio.exe) | 38,618,405 | `d4795a9ab623c60b449d8c5e9e2eb35d3ec13ce4e904bcf89a50bd1d764cf1fc` |
| [FFmpeg-corresponding-source.tar.gz](https://github.com/duongdvh/Creator-Auto-Studio/releases/download/v1.3.0/FFmpeg-corresponding-source.tar.gz) | 108,470,482 | `6f2f8e53260ed43494d6d3cda07292c8e6a6f9f6d8415d048821720f5b03c978` |
| [QUICK_START_EXE.md](https://github.com/duongdvh/Creator-Auto-Studio/releases/download/v1.3.0/QUICK_START_EXE.md) | 6,450 | `4e427aeb5d43203e2558f58a936c9d5c6a008577a4db35a2061c82083f4089d8` |
| [SHA256SUMS.txt](https://github.com/duongdvh/Creator-Auto-Studio/releases/download/v1.3.0/SHA256SUMS.txt) | 193 | `1dad07702211837625015acf4d3e0a158e78b7627bfa3c75725b429581b7a947` |
| [THIRD_PARTY.md](https://github.com/duongdvh/Creator-Auto-Studio/releases/download/v1.3.0/THIRD_PARTY.md) | 1,973 | `07cf134c61d5d5f991a0e806fed0d7b794241a9dd90fc04ae531dccc72c1d92d` |

Independent test environment: GitHub-hosted **Windows Server 2025 Datacenter**, build 10.0.26100, runner image `windows-2025-vs2026` (version `20261213.340.1`). This is a separate newly provisioned runner, with restricted PATH and fresh application data; it is **not** a consumer Windows 10/11 installation freshly installed from ISO. The test establishes independence from Python/FFmpeg on PATH, not compatibility with every Windows installation. The release's EXE digest and byte size above are confirmed from the [public GitHub release API](https://api.github.com/repos/duongdvh/Creator-Auto-Studio/releases/tags/v1.3.0); the CI independent job verified the tested EXE against the generated checksum manifest. The published executable was not separately downloaded and rehashed locally during this report verification.

No live paid API calls or live social-account posting were performed. No v1.2.0 release assets were changed.

## Actual V1.2.0 release results — PASS (2026-12-27)

- Tested commit: `3de3168143c9406d775811cef1be433025045079`.
- [Windows CI and release run #9](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52099013480): Windows and release jobs completed successfully.
- [GitHub Release v1.2.0](https://github.com/duongdvh/Creator-Auto-Studio/releases/tag/v1.2.0) verified after publication.

| Check | Observed result |
|---|---|
| Python, package consistency, FFmpeg/ffprobe capabilities | PASS; no broken requirements |
| Python compile and JS/i18n checks | PASS; 96 unique DOM IDs, 192 matching translation keys |
| Unit, provider contract and integration tests | 24 collected: 23 passed; 1 deliberately skipped (non-Windows-only vault test) |
| OAuth PKCE/state local callback, credential refresh, destination/duplicate checks | PASS with fixture responses |
| DPAPI, real FFmpeg render/mix, SRT and ZIP | PASS on Windows |
| Source server and Chromium smoke | PASS; offline draft, render, download, schedule, language |
| Dependency audit | PASS; no known vulnerabilities found on the run date |
| PyInstaller Windows x64 portable build | PASS; 14,497,363 bytes |
| Packaged EXE and Chromium smoke | PASS; same real render and ZIP flow |
| Release upload | PASS; EXE, SHA256SUMS.txt and QUICK_START_EXE.md published |

**Verified release EXE SHA-256:** `f860299d2c8b8268548187cd0b772e72a52799ebdb47145ac09ba89061963c98`.

Live paid provider calls, approved real social account posting, and the actual first-time FFmpeg download on a clean consumer PC were not performed. Provider request contracts, checksum/extraction fixtures, real local rendering, and the executable were tested. Follow the live acceptance checklist before enabling API posting on an actual account.

## Verification scope

The source/EXE release gate is [Windows CI and portable release](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml). It performs Python compile, frontend static checks, unit/contract/integration tests (Windows DPAPI, real FFmpeg rendering/ZIP, fake provider responses, OAuth local callback state/PKCE, duplicate/uncertain upload recovery), live Chromium on the source server, dependency audit, PyInstaller build, live Chromium on the packaged EXE and SHA-256 generation. Only passing gates may publish the corresponding release; v1.3.0 additionally requires the independent Windows EXE verification gate. See workflow job logs for exact counts and results.

API tests validate requests, response parsing and guardrails with simulated credentials/data; they are not evidence of live service approval, actual billing or successful public posts. Real provider credentials, approved projects, quotas and human review are still needed. Follow the live acceptance checklist in [API_INTEGRATION.md](API_INTEGRATION.md). The FFmpeg installer contract tests archive checksum and extraction with a fixture, not a network download. A real first-use download can be checked on a clean Windows x64 machine.

Historical baseline: V1.1 [CI run 52097450254](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52097450254) passed 12 tests, with one non-Windows-specific test skipped, Chromium smoke and dependency audit. V1.2 and V1.3 passed their own respective gates.

## Run locally (developer)

```powershell
python -m pip install -r requirements-build.txt
python -m unittest discover -s tests -v
node tests/static_check.mjs
python -m playwright install chromium
python tests/browser_smoke.py
```

Install FFmpeg/ffprobe first. No real keys, posts or personal project data are needed by tests.


