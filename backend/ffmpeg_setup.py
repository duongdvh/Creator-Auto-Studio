"""Optional one-click, user-initiated download from the FFmpeg Windows distributor.
The GPL executable is downloaded by the user, not redistributed inside the MIT app.
Pinned archive SHA-256: Microsoft winget-pkgs Gyan.FFmpeg 8.1.2 installer manifest.
"""
import hashlib
import os
import shutil
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

VERSION="8.1.2"
URL="https://github.com/GyanD/codexffmpeg/releases/download/8.1.2/ffmpeg-8.1.2-full_build.zip"
SHA256="b8cdefab5f50590a076c27c2b56b0294a0e6154faeded28ba1ba05ebc4f801f57"
MEMBER="ffmpeg-8.1.2-full_build/bin/ffmpeg.exe"
MAX_BYTES=350*1024*1024


def ffmpeg_path(root):
    local=Path(root)/"tools"/"ffmpeg.exe"
    return str(local) if local.is_file() else shutil.which("ffmpeg")


def install(root):
    if os.name!="nt":
        raise ValueError("Automatic FFmpeg setup is Windows-only.")
    root=Path(root)
    target=root/"tools"
    target.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as temp:
        archive=Path(temp)/"ffmpeg.zip"
        digest=hashlib.sha256()
        deadline=time.monotonic()+600
        with urllib.request.urlopen(URL,timeout=30) as response, archive.open("wb") as out:
            size=0
            while chunk:=response.read(1024*1024):
                size+=len(chunk)
                if size>MAX_BYTES or time.monotonic()>deadline:
                    raise ValueError("FFmpeg download exceeded limit.")
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest()!=SHA256:
            raise ValueError("FFmpeg archive checksum mismatch; not installed.")
        with zipfile.ZipFile(archive) as z:
            info=z.getinfo(MEMBER)
            if not 1<=info.file_size<=MAX_BYTES:
                raise ValueError("Invalid FFmpeg archive.")
            exe=Path(temp)/"ffmpeg.exe"
            with z.open(info) as source,exe.open("wb") as out:
                shutil.copyfileobj(source,out)
            os.replace(exe,target/"ffmpeg.exe")
    return target/"ffmpeg.exe"

