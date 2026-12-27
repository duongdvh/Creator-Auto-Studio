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

The source/EXE release gate is [Windows CI and portable release](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml). It performs Python compile, frontend static checks, unit/contract/integration tests (Windows DPAPI, real FFmpeg rendering/ZIP, fake provider responses, OAuth local callback state/PKCE, duplicate/uncertain upload recovery), live Chromium on the source server, dependency audit, PyInstaller build, live Chromium on the packaged EXE and SHA-256 generation. Only a passing run may publish v1.2.0. See workflow job logs for exact counts and results.

API tests validate requests, response parsing and guardrails with simulated credentials/data; they are not evidence of live service approval, actual billing or successful public posts. Real provider credentials, approved projects, quotas and human review are still needed. Follow the live acceptance checklist in [API_INTEGRATION.md](API_INTEGRATION.md). The FFmpeg installer contract tests archive checksum and extraction with a fixture, not a network download. A real first-use download can be checked on a clean Windows x64 machine.

Historical baseline: V1.1 [CI run 52097450254](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52097450254) passed 12 tests, with one non-Windows-specific test skipped, Chromium smoke and dependency audit. V1.2 must pass its own gate.

## Run locally (developer)

```powershell
python -m pip install -r requirements-build.txt
python -m unittest discover -s tests -v
node tests/static_check.mjs
python -m playwright install chromium
python tests/browser_smoke.py
```

Install FFmpeg/ffprobe first. No real keys, posts or personal project data are needed by tests.


