"""Local FFmpeg renderer. Inputs are user-owned files copied into assets/."""
import os
import shutil
import subprocess
import textwrap
import zipfile
from pathlib import Path
from .config import PLATFORMS
from .ffmpeg_setup import ffmpeg_path

VISUAL = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".mkv"}
AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}
FONT = {".ttf", ".otf"}
MAX_ASSET_BYTES = 500 * 1024 * 1024
FORMATS = {".png": "image2", ".jpg": "image2", ".jpeg": "image2", ".webp": "image2",
           ".mp4": "mov", ".mov": "mov", ".mkv": "matroska", ".wav": "wav",
           ".mp3": "mp3", ".m4a": "mov", ".aac": "aac", ".flac": "flac", ".ogg": "ogg"}


class RenderError(Exception):
    pass


def available_assets(root):
    return sorted(p.name for p in root.iterdir() if p.is_file() and not p.is_symlink()
                  and p.suffix.lower() in VISUAL | AUDIO | FONT and p.stat().st_size <= MAX_ASSET_BYTES)


def asset(root, name, extensions):
    if name is None or name == "":
        return None
    if not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name:
        raise ValueError("Choose a file from the assets folder")
    path = root / name
    if path.resolve().parent != root.resolve() or not path.is_file() or path.is_symlink() or path.suffix.lower() not in extensions or path.stat().st_size > MAX_ASSET_BYTES:
        raise ValueError("Invalid or oversized local asset")
    return path.resolve()


def options(root, payload):
    duration = payload.get("duration", 15)
    if type(duration) is not int or not 5 <= duration <= 120:
        raise ValueError("Duration must be 5–120 seconds")
    border = payload.get("border", False)
    if type(border) is not bool:
        raise ValueError("Invalid border flag")
    font_name = payload.get("font_name", "Arial")
    if not isinstance(font_name, str) or not 1 <= len(font_name) <= 60 or not all(c.isalnum() or c in " -" for c in font_name):
        raise ValueError("Invalid font family")
    return {"duration": duration, "border": border, "font_name": font_name,
            **{key: asset(root, payload.get(key), extensions) for key, extensions in (
                ("visual", VISUAL), ("voice", AUDIO), ("music", AUDIO),
                ("intro", VISUAL), ("outro", VISUAL), ("font", FONT))}}


def stamp(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    whole, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02},{ms:03}"


def subtitles(script, duration, offset=0):
    # Split long lines into readable cues. The text is never interpreted as a filter expression.
    chunks = []
    for line in script.splitlines():
        clean = line.replace("<", "‹").replace(">", "›").replace("{", "(").replace("}", ")").strip()
        chunks.extend(textwrap.wrap(clean, width=48, break_long_words=True))
    chunks = chunks[:max(1, duration // 2)] or ["Creator Auto Studio"]
    # Preserve the entire script in script.txt; the timed preview is an excerpt if too long.
    step = duration / len(chunks)
    return "\n\n".join(f"{i+1}\n{stamp(offset+i*step)} --> {stamp(offset+(i+1)*step)}\n{text}" 
                         for i, text in enumerate(chunks)) + "\n"


def render_complete(root, job_id):
    """Both final artifacts must exist and be nonempty before scheduling."""
    folder = root / "renders" / job_id
    try:
        return all((folder / name).is_file() and (folder / name).stat().st_size > 0
                   for name in ("video.mp4", "quick-post.zip"))
    except OSError:
        return False


def render(root, job, opts):
    ffmpeg = ffmpeg_path(root)
    if not ffmpeg:
        raise RenderError("ffmpeg_missing")
    folder = root / "renders" / job["id"]
    folder.mkdir(parents=True, exist_ok=True)
    duration = opts["duration"]
    intro, outro = opts["intro"], opts["outro"]
    prefix = 2 if intro else 0
    total = duration + prefix + (2 if outro else 0)
    subtitles_text = subtitles(job["script"], duration, prefix)
    (folder / "captions.srt").write_text(subtitles_text, encoding="utf-8")
    # Main clip subtitles need local timestamps (before intro/outro concat).
    (folder / "main.srt").write_text(subtitles(job["script"], duration), encoding="utf-8")
    for filename, value in (("script.txt", job["script"]), ("caption.txt", job["caption"]),
                            ("hashtags.txt", job["hashtags"])):
        (folder / filename).write_text(value + "\n", encoding="utf-8")

    font_dir = folder / "fonts"
    if opts["font"]:
        font_dir.mkdir(exist_ok=True)
        shutil.copyfile(opts["font"], font_dir / ("custom" + opts["font"].suffix.lower()))
    font_option = ":fontsdir=fonts" if opts["font"] else ""
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]
    index = 0

    def visual_input(path):
        nonlocal index
        n = index
        index += 1
        if path is None:
            command.extend(["-f", "lavfi", "-i", "color=c=0x183c45:s=720x1280:r=30"])
        elif path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            command.extend(["-protocol_whitelist", "file,pipe", "-f", FORMATS[path.suffix.lower()], "-loop", "1", "-framerate", "30", "-i", str(path)])
        else:
            command.extend(["-protocol_whitelist", "file,pipe", "-f", FORMATS[path.suffix.lower()], "-stream_loop", "-1", "-i", str(path)])
        return n

    def audio_input(path, loop=False):
        nonlocal index
        n = index
        index += 1
        command.extend(["-protocol_whitelist", "file,pipe", "-f", FORMATS[path.suffix.lower()]])
        if loop:
            command.extend(["-stream_loop", "-1"])
        command.extend(["-i", str(path)])
        return n

    parts = []
    if intro:
        parts.append((visual_input(intro), 2, False))
    parts.append((visual_input(opts["visual"]), duration, True))
    if outro:
        parts.append((visual_input(outro), 2, False))
    voice_idx = audio_input(opts["voice"]) if opts["voice"] else None
    music_idx = audio_input(opts["music"], True) if opts["music"] else None
    if voice_idx is None and music_idx is None:
        silent_idx = index
        command.extend(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"])

    graph = []
    size = "696:1256" if opts["border"] else "720:1280"
    for k, (n, length, main) in enumerate(parts):
        filters = f"[{n}:v]fps=30,scale={size}:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x183c45,setsar=1,format=yuv420p,trim=duration={length},setpts=PTS-STARTPTS"
        if main:
            filters += f",subtitles=main.srt{font_option}:force_style='FontName={opts['font_name']},FontSize=17,Alignment=2,MarginV=40,Outline=2'"
        graph.append(filters + f"[v{k}]")
    if len(parts) > 1:
        graph.append("".join(f"[v{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]")
        video_map = "[v]"
    else:
        video_map = "[v0]"
    audio = []
    if voice_idx is not None:
        graph.append(f"[{voice_idx}:a]atrim=duration={duration},asetpts=PTS-STARTPTS,adelay={prefix*1000}:all=1,apad[voice]")
        audio.append("[voice]")
    if music_idx is not None:
        graph.append(f"[{music_idx}:a]volume=0.18,apad[music]")
        audio.append("[music]")
    if len(audio) == 2:
        graph.append("".join(audio) + "amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]")
        audio_map = "[a]"
    elif audio:
        audio_map = audio[0]
    else:
        audio_map = f"{silent_idx}:a"
    temporary = folder / "rendering.mp4"
    command.extend(["-filter_complex_threads", "2", "-filter_complex", ";".join(graph), "-map", video_map, "-map", audio_map,
                    "-t", str(total), "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "23",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", temporary.name])
    try:
        result = subprocess.run(command, cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                timeout=600, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode or not temporary.is_file():
            # Raw FFmpeg output may include private paths. Keep it out of logs and API.
            raise RenderError("ffmpeg_failed")
        os.replace(temporary, folder / "video.mp4")
    except subprocess.TimeoutExpired as exc:
        raise RenderError("ffmpeg_timeout") from exc
    finally:
        temporary.unlink(missing_ok=True)
    make_pack(folder)
    return folder / "video.mp4"


def make_pack(folder):
    expected = ["video.mp4", "captions.srt", "script.txt", "caption.txt", "hashtags.txt"]
    for name in expected:
        if not (folder / name).is_file():
            raise RenderError("render_missing")
    pack = folder / "quick-post.zip"
    temporary = folder / "quick-post.tmp"
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_STORED) as z:
            for name in expected:
                z.write(folder / name, name)
            z.writestr("UPLOAD_LINKS.txt", "\n".join(f"{p}: {url}" for p, url in PLATFORMS.items()))
            z.writestr("README.txt", "Review video, captions, account, privacy and content rights before uploading manually.\n")
        os.replace(temporary, pack)
    finally:
        temporary.unlink(missing_ok=True)
    return pack
