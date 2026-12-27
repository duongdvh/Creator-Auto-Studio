# TEST_REPORT — Creator Auto Studio V1.2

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

