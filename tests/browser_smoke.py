"""Launch the actual loopback server and test the UI in Chromium with fake content only."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8765"


def bootstrap(process):
    for _ in range(160):
        if process.poll() is not None:
            raise RuntimeError("Local server stopped before becoming ready")
        try:
            with urllib.request.urlopen(URL + "/api/bootstrap", timeout=1) as response:
                return json.load(response)
        except OSError:
            time.sleep(0.25)
    raise RuntimeError("Loopback server did not respond")


def main():
    with tempfile.TemporaryDirectory(prefix="studio-browser-") as folder:
        env = {**os.environ, "CREATOR_STUDIO_DATA": folder}
        exe = os.environ.get("CREATOR_STUDIO_TEST_EXE")
        if exe and os.name == "nt":
            env["PATH"] = os.environ["SystemRoot"] + r"\System32;" + os.environ["SystemRoot"]
        command = [exe, "--no-browser"] if exe else [sys.executable, "-m", "backend.app", "--no-browser"]
        with subprocess.Popen(command,
                              cwd=ROOT, env=env) as process:
            try:
                boot = bootstrap(process)
                assert boot["language"] == "vi"
                if exe:
                    with urllib.request.urlopen(URL + "/api/ffmpeg", timeout=3) as response:
                        status = json.load(response)
                    assert status["source"] == "bundled" and status["available"], status
                with urllib.request.urlopen(URL + "/api/settings", timeout=3) as response:
                    bound_data = json.load(response)["data_folder"]
                if Path(bound_data).resolve() != Path(folder).resolve():
                    raise RuntimeError("Port 8765 belongs to another local instance; no test changes made")
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    page = browser.new_page(accept_downloads=True)
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(URL)
                    expect(page.locator("#metricJobs")).to_have_text("0", timeout=15000)
                    page.locator('[data-view="studio"]').click()
                    page.locator("#idea").fill("Local browser smoke test")
                    page.locator('#jobSkills input[value="hoat-hinh-ke-chuyen"]').check()
                    page.locator("#previewPrompt").click()
                    expect(page.locator("#promptText")).to_contain_text("Local browser smoke test")
                    page.locator("#aiProvider").select_option("openai")
                    expect(page.locator("#aiModel")).not_to_have_value("")
                    page.once("dialog", lambda dialog: dialog.dismiss())
                    page.locator("#createDraft").click()
                    expect(page.locator("#jobEditor")).not_to_be_visible()
                    page.locator("#aiProvider").select_option("mock")
                    page.locator("#createDraft").click()
                    expect(page.locator("#jobEditor")).to_be_visible(timeout=15000)
                    expect(page.locator("#scriptText")).not_to_have_value("")
                    page.locator("#scriptText").fill("A short local test script.")
                    page.locator("#duration").fill("5")
                    page.locator("#renderJob").click()
                    expect(page.locator("#renderOutput")).to_be_visible(timeout=120000)
                    with page.expect_download(timeout=15000) as pending:
                        page.locator("#packLink").click()
                    download = pending.value
                    destination = Path(folder) / "verified-pack.zip"
                    download.save_as(destination)
                    assert not (Path(folder) / "tools" / "ffmpeg.exe").exists()
                    with zipfile.ZipFile(destination) as pack:
                        assert pack.testzip() is None
                        assert "video.mp4" in pack.namelist()
                    page.locator('[data-view="schedule"]').click()
                    expect(page.locator("#scheduleJob")).not_to_have_value("")
                    future = datetime.fromisoformat(boot["server_time"]) + timedelta(hours=1)
                    page.locator("#scheduleTime").fill(future.strftime("%Y-%m-%dT%H:%M"))
                    page.locator("#jitter").fill("0")
                    page.locator("#scheduleBatch").click()
                    expect(page.locator("#scheduleRows")).to_contain_text("YouTube", timeout=15000)
                    page.locator('[data-view="settings"]').click()
                    expect(page.locator("#installFfmpeg")).to_be_disabled()
                    expect(page.locator("#connectYoutube")).to_be_visible()
                    page.locator("#language").select_option("en")
                    page.locator("#saveSettings").click()
                    expect(page.locator("html")).to_have_attribute("lang", "en", timeout=15000)
                    expect(page.locator("#metricJobs")).to_have_text("1", timeout=15000)
                    assert not errors, errors
                    browser.close()
                print("PASS: real server, Chromium UI, mock draft, FFmpeg render, ZIP download, schedule, language toggle")
            finally:
                if exe and os.name == "nt":
                    subprocess.run(["taskkill","/PID",str(process.pid),"/T","/F"],capture_output=True,check=False)
                else:
                    process.terminate()
                process.wait(timeout=15)


if __name__ == "__main__":
    main()
