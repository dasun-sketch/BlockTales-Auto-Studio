from __future__ import annotations

import json
import shutil
import subprocess
import textwrap
import time
import wave
from datetime import datetime
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

from backend.database import ROOT_DIR


EXPORT_DIR = ROOT_DIR / "exports"
WORK_DIR = ROOT_DIR / "data" / "render_work"
WIDTH, HEIGHT = 720, 1280


def _font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            try:
                return ImageFont.truetype(str(candidate), size)
            except OSError:
                pass
    return ImageFont.load_default()


def _draw_rook(draw: ImageDraw.ImageDraw, cx: int, ground: int):
    # Temporary geometric stand-in; replace with approved ROOK artwork in Character Studio.
    draw.ellipse((cx - 95, ground - 28, cx + 95, ground + 10), fill=(20, 20, 22))
    draw.rectangle((cx - 63, ground - 250, cx + 63, ground - 70), fill=(25, 26, 29), outline=(210, 60, 68), width=4)
    draw.rectangle((cx - 58, ground - 370, cx + 58, ground - 252), fill=(224, 216, 199), outline=(30, 30, 32), width=4)
    draw.polygon([(cx - 58, ground - 365), (cx - 20, ground - 430), (cx + 2, ground - 367),
                  (cx + 42, ground - 423), (cx + 57, ground - 350)], fill=(238, 238, 232))
    draw.ellipse((cx - 30, ground - 325, cx - 18, ground - 313), fill=(25, 25, 28))
    draw.ellipse((cx + 18, ground - 325, cx + 30, ground - 313), fill=(25, 25, 28))
    draw.rectangle((cx - 16, ground - 205, cx + 16, ground - 175), fill=(190, 48, 56))
    draw.rectangle((cx - 92, ground - 75, cx - 42, ground - 5), fill=(232, 232, 226))
    draw.rectangle((cx + 42, ground - 75, cx + 92, ground - 5), fill=(232, 232, 226))


def create_scene_image(title: str, scene: dict, index: int, output: Path) -> None:
    # Procedural block-world art keeps the renderer asset-light and friendly to
    # integrated graphics. Uploaded ROOK art is composited as a foreground layer.
    palettes = [
        ((19, 34, 57), (76, 104, 130), (225, 135, 88)),
        ((31, 29, 51), (100, 65, 83), (235, 113, 88)),
        ((18, 43, 53), (69, 105, 108), (216, 176, 112)),
        ((36, 31, 48), (97, 69, 91), (202, 110, 103)),
        ((20, 38, 43), (75, 102, 93), (210, 181, 124)),
    ]
    top, horizon_color, accent = palettes[index % len(palettes)]
    image = Image.new("RGB", (WIDTH, HEIGHT), top)
    draw = ImageDraw.Draw(image)

    # Atmospheric vertical gradient.
    for y in range(0, 900):
        t = y / 900
        color = tuple(int(top[i] * (1 - t) + horizon_color[i] * t) for i in range(3))
        draw.line((0, y, WIDTH, y), fill=color)

    # Soft sun and distant cloud banks.
    draw.ellipse((500, 150, 620, 270), fill=tuple(min(255, c + 35) for c in accent))
    cloud = tuple(min(255, c + 22) for c in horizon_color)
    for x, y, scale in [(70, 250, 1), (430, 330, 0.8), (250, 175, 0.55)]:
        w, h = int(115 * scale), int(24 * scale)
        draw.rectangle((x, y, x + w, y + h), fill=cloud)
        draw.rectangle((x + 20 * scale, y - 15 * scale, x + 78 * scale, y + h), fill=cloud)

    # Layered voxel skyline with shaded side faces.
    building_colors = [(43, 57, 75), (50, 59, 76), (57, 61, 73), (39, 56, 67)]
    for n in range(9):
        x = n * 92 - 25
        h = 130 + ((n * 67 + index * 29) % 190)
        y = 755 - h
        w = 72
        front = building_colors[n % len(building_colors)]
        side = tuple(max(0, v - 17) for v in front)
        roof = tuple(min(255, v + 17) for v in front)
        draw.polygon([(x, y), (x + 16, y - 13), (x + w + 16, y - 13), (x + w, y)], fill=roof)
        draw.polygon([(x + w, y), (x + w + 16, y - 13), (x + w + 16, 755), (x + w, 755)], fill=side)
        draw.rectangle((x, y, x + w, 755), fill=front)
        for wy in range(y + 24, 730, 38):
            for wx in (x + 13, x + 42):
                if wy < 755:
                    draw.rectangle((wx, wy, wx + 12, wy + 17), fill=accent)

    # Perspective floor and a raised block stage.
    draw.polygon([(0, 755), (WIDTH, 755), (WIDTH, 930), (0, 930)], fill=(31, 39, 47))
    for x in range(-500, 1300, 95):
        draw.line((WIDTH // 2, 755, x, 930), fill=(67, 78, 83), width=2)
    for y in (790, 835, 890):
        draw.line((0, y, WIDTH, y), fill=(59, 70, 77), width=2)
    draw.polygon([(120, 830), (360, 775), (600, 830), (360, 885)], fill=(68, 77, 83))
    draw.polygon([(120, 830), (360, 885), (360, 920), (120, 865)], fill=(43, 51, 58))
    draw.polygon([(360, 885), (600, 830), (600, 865), (360, 920)], fill=(34, 42, 49))
    draw.line((120, 830, 360, 775, 600, 830), fill=accent, width=4)

    # Foreground block props add depth cues without expensive 3D rendering.
    for x, y, size in [(42, 720, 42), (625, 690, 55), (555, 820, 30)]:
        draw.polygon([(x, y), (x + size // 2, y - 18), (x + size, y), (x + size // 2, y + 18)], fill=accent)
        draw.polygon([(x, y), (x + size // 2, y + 18), (x + size // 2, y + 18 + size), (x, y + size)], fill=(66, 57, 57))
        draw.polygon([(x + size // 2, y + 18), (x + size, y), (x + size, y + size - 18), (x + size // 2, y + size + 18)], fill=(48, 48, 55))

    character_dir = ROOT_DIR / "assets" / "characters" / "rook"
    beat = str(scene.get("beat", "")).upper()
    preferred_slot = {"HOOK": "surprised", "CONFLICT": "angry", "TURN": "surprised",
                      "PAYOFF": "happy", "ENDING": "happy"}.get(beat, "idle")
    rook_candidates = sorted(character_dir.glob(f"{preferred_slot}.*")) or sorted(character_dir.glob("front.*"))
    rook_used = False
    if rook_candidates:
        try:
            rook = Image.open(rook_candidates[0]).convert("RGBA")
            rook.thumbnail((330, 500))
            image.paste(rook, ((WIDTH - rook.width) // 2, 300), rook)
            rook_used = True
        except Exception:
            rook_used = False
    if not rook_used:
        _draw_rook(draw, WIDTH // 2, 825)

    # Editorial lower-third panel with a clear information hierarchy.
    draw.rectangle((0, 940, WIDTH, HEIGHT), fill=(15, 18, 22))
    draw.rectangle((0, 940, WIDTH, 948), fill=accent)
    draw.text((42, 974), "BLOCKTALES  /  EVERY BLOCK HAS A STORY", font=_font(15, True), fill=(175, 181, 185))
    draw.text((42, 1012), f"{index + 1:02d}  /  {beat or 'SCENE'}", font=_font(20, True), fill=accent)
    visual_lines = textwrap.wrap(str(scene.get("visual", "")), width=76)[:2]
    if visual_lines:
        draw.multiline_text((42, 1043), "\n".join(visual_lines), font=_font(13), fill=(143, 151, 158), spacing=3)
    narration = str(scene.get("narration", "")).strip()
    narration_lines = textwrap.wrap(narration, width=43)[:4]
    draw.multiline_text((42, 1090), "\n".join(narration_lines), font=_font(22, True), fill=(244, 241, 234), spacing=9)
    if not rook_used:
        draw.text((42, 1238), "PLACEHOLDER CHARACTER  ·  UPLOAD APPROVED ROOK ART", font=_font(10), fill=(128, 132, 137))
    image.save(output, quality=92)


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def list_voice_options() -> dict:
    try:
        import pyttsx3
    except ImportError as exc:
        raise RuntimeError("Offline voice requires pyttsx3. Install requirements.txt and restart the backend.") from exc
    engine = pyttsx3.init()
    try:
        available = engine.getProperty("voices") or []
        voices = []
        for voice in available:
            languages = []
            for language in getattr(voice, "languages", []) or []:
                if isinstance(language, bytes):
                    language = language.decode("utf-8", errors="ignore")
                languages.append(str(language).strip("\\x00"))
            gender = str(getattr(voice, "gender", "") or "unknown").lower()
            voices.append({
                "id": str(voice.id),
                "name": str(getattr(voice, "name", voice.id)),
                "gender": gender,
                "languages": languages,
            })
        preferred = next(
            (voice for voice in voices if voice["gender"] == "male" or "male" in voice["name"].lower()),
            voices[0] if voices else None,
        )
        return {"voices": voices, "default_voice_id": preferred["id"] if preferred else ""}
    finally:
        engine.stop()


def synthesize_voice(
    text: str,
    output: Path,
    voice_id: str = "",
    rate: int = 172,
    volume: float = 0.95,
) -> dict:
    try:
        import pyttsx3
    except ImportError as exc:
        raise RuntimeError("Offline voice requires pyttsx3. Install requirements.txt and restart the backend.") from exc
    engine = pyttsx3.init()
    try:
        available = engine.getProperty("voices") or []
        if voice_id:
            if not any(str(voice.id) == voice_id for voice in available):
                raise RuntimeError("The selected Windows speech voice is no longer available. Choose another voice.")
            engine.setProperty("voice", voice_id)
        engine.setProperty("rate", max(120, min(220, int(rate))))
        engine.setProperty("volume", max(0.0, min(1.0, float(volume))))
        engine.save_to_file(text, str(output))
        engine.runAndWait()
    finally:
        engine.stop()
    if not output.exists() or output.stat().st_size < 1000:
        raise RuntimeError("Windows speech engine did not create an audio file.")
    return {"audio_path": str(output), "voice": voice_id or "Windows SAPI (system default)"}


def render_short(
    project_id: int,
    title: str,
    scenes: list[dict],
    narration: str,
    voice_id: str = "",
    voice_rate: int = 172,
    voice_volume: float = 0.95,
    progress_callback: Callable[[int], None] | None = None,
) -> dict:
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add its bin folder to PATH.")
    if not scenes:
        raise RuntimeError("This project has no scenes to render.")
    if not narration.strip():
        raise RuntimeError("Narration is empty. Add narration before rendering.")

    def report(value: int) -> None:
        if progress_callback:
            try:
                progress_callback(max(0, min(99, value)))
            except Exception:
                pass

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    work = WORK_DIR / f"project_{project_id}"
    work.mkdir(parents=True, exist_ok=True)
    audio = work / "narration.wav"
    report(5)
    voice_result = synthesize_voice(narration, audio, voice_id, voice_rate, voice_volume)
    with wave.open(str(audio), "rb") as wav:
        audio_duration = wav.getnframes() / float(wav.getframerate() or 1)
    if audio_duration <= 0:
        raise RuntimeError("The generated narration audio is empty.")

    scene_weights = [max(1, len(str(scene.get("narration", "")).split())) for scene in scenes]
    total_weight = sum(scene_weights) or len(scenes)
    entries = []
    for index, scene in enumerate(scenes):
        frame = work / f"scene_{index + 1:02d}.png"
        create_scene_image(title, scene, index, frame)
        duration = max(2.0, audio_duration * scene_weights[index] / total_weight)
        entries.append((frame, duration))
        report(18 + int(17 * (index + 1) / len(scenes)))

    concat = work / "concat.txt"
    lines = []
    for frame, duration in entries:
        safe = str(frame.resolve()).replace("\\", "/").replace("'", "'\\''")
        lines.extend([f"file '{safe}'", f"duration {duration:.3f}"])
    last_frame = str(entries[-1][0].resolve()).replace("\\", "/").replace("'", "'\\''")
    lines.append(f"file '{last_frame}'")
    concat.write_text("\n".join(lines), encoding="utf-8")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = EXPORT_DIR / f"blocktales_{project_id}_{stamp}.mp4"
    progress_file = work / "ffmpeg_progress.txt"
    log_file = work / "ffmpeg_error.log"
    command = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat),
        "-i", str(audio),
        "-vf", "zoompan=z='min(zoom+0.00025,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-progress", f"file:{progress_file.resolve().as_posix()}", "-nostats", str(output),
    ]
    progress_file.unlink(missing_ok=True)
    report(40)
    started = time.monotonic()
    with log_file.open("w", encoding="utf-8", errors="replace") as error_log:
        process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=error_log, text=True)
        last_report = -1
        while process.poll() is None:
            if time.monotonic() - started > 900:
                process.kill()
                process.wait()
                raise RuntimeError("FFmpeg render exceeded the 15-minute safety limit.")
            try:
                if progress_file.is_file():
                    progress_text = progress_file.read_text(encoding="utf-8", errors="ignore")
                    for line in reversed(progress_text.splitlines()):
                        if line.startswith("out_time_ms="):
                            elapsed = int(line.split("=", 1)[1]) / 1_000_000
                            current = 40 + int(55 * min(1.0, elapsed / max(audio_duration, 0.1)))
                            if current != last_report:
                                report(current)
                                last_report = current
                            break
            except (OSError, ValueError):
                pass
            time.sleep(0.35)
        return_code = process.returncode

    if return_code != 0 or not output.is_file() or output.stat().st_size < 1024:
        error_text = log_file.read_text(encoding="utf-8", errors="replace")[-1600:]
        raise RuntimeError("FFmpeg render failed: " + (error_text or "No valid MP4 was created."))
    report(99)
    return {
        "video_path": str(output),
        "file_name": output.name,
        "size_bytes": output.stat().st_size,
        "width": WIDTH, "height": HEIGHT, "fps": 30,
        "voice": voice_result["voice"],
        "duration_seconds": round(audio_duration, 2),
    }
