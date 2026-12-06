from __future__ import annotations

import json
import shutil
import subprocess
import textwrap
import wave
from datetime import datetime
from pathlib import Path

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
    palettes = [(31, 34, 40), (42, 39, 42), (35, 42, 48), (45, 35, 39), (30, 39, 39)]
    base = palettes[index % len(palettes)]
    image = Image.new("RGB", (WIDTH, HEIGHT), base)
    draw = ImageDraw.Draw(image)
    for y in range(0, HEIGHT, 80):
        shade = tuple(max(0, c - 8) for c in base)
        draw.line((0, y, WIDTH, y), fill=shade, width=1)
    draw.rectangle((0, 0, WIDTH, 12), fill=(205, 55, 63))
    draw.text((48, 52), "BLOCKTALES  /  EVERY BLOCK HAS A STORY", font=_font(17, True), fill=(205, 200, 190))
    draw.text((48, 118), f"{index + 1:02d}  /  {scene.get('beat', 'SCENE')}", font=_font(23, True), fill=(221, 76, 82))
    character_dir = ROOT_DIR / "assets" / "characters" / "rook"
    beat = str(scene.get("beat", "")).upper()
    preferred_slot = {"HOOK": "surprised", "CONFLICT": "angry", "TURN": "surprised",
                      "PAYOFF": "happy", "ENDING": "happy"}.get(beat, "idle")
    rook_candidates = sorted(character_dir.glob(f"{preferred_slot}.*")) or sorted(character_dir.glob("front.*"))
    rook_used = False
    if rook_candidates:
        try:
            rook = Image.open(rook_candidates[0]).convert("RGBA")
            rook.thumbnail((330, 480))
            image.paste(rook, ((WIDTH - rook.width) // 2, 380), rook)
            rook_used = True
        except Exception:
            rook_used = False
    if not rook_used:
        _draw_rook(draw, WIDTH // 2, 790)
    draw.rectangle((0, 900, WIDTH, HEIGHT), fill=(18, 19, 21))
    draw.text((48, 938), title[:46], font=_font(24, True), fill=(240, 237, 229))
    visual = "\n".join(textwrap.wrap(scene.get("visual", ""), width=54))
    draw.multiline_text((48, 970), visual, font=_font(15), fill=(164, 160, 153), spacing=5)
    text = "\n".join(textwrap.wrap(scene.get("narration", ""), width=42))
    draw.multiline_text((48, 1035), text, font=_font(23), fill=(226, 224, 218), spacing=10)
    if not rook_used:
        draw.text((48, 1205), "GEOMETRIC ROOK PLACEHOLDER — UPLOAD APPROVED ART", font=_font(11), fill=(150, 145, 140))
    image.save(output, quality=90)


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def synthesize_voice(text: str, output: Path) -> dict:
    try:
        import pyttsx3
    except ImportError as exc:
        raise RuntimeError("Offline voice requires pyttsx3. Install requirements.txt and restart the backend.") from exc
    engine = pyttsx3.init()
    engine.setProperty("rate", 172)
    engine.setProperty("volume", 0.95)
    engine.save_to_file(text, str(output))
    engine.runAndWait()
    engine.stop()
    if not output.exists() or output.stat().st_size < 1000:
        raise RuntimeError("Windows speech engine did not create an audio file.")
    return {"audio_path": str(output), "voice": "Windows SAPI (system default)"}


def render_short(project_id: int, title: str, scenes: list[dict], narration: str) -> dict:
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add its bin folder to PATH.")
    if not scenes:
        raise RuntimeError("This project has no scenes to render.")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    work = WORK_DIR / f"project_{project_id}"
    work.mkdir(parents=True, exist_ok=True)
    audio = work / "narration.wav"
    synthesize_voice(narration, audio)
    # Match each visual beat to its share of the spoken narration instead of
    # truncating a longer voice track at the last still frame.
    with wave.open(str(audio), "rb") as wav:
        audio_duration = wav.getnframes() / float(wav.getframerate() or 1)
    scene_weights = [max(1, len(str(scene.get("narration", "")).split())) for scene in scenes]
    total_weight = sum(scene_weights) or len(scenes)
    entries = []
    for index, scene in enumerate(scenes):
        frame = work / f"scene_{index + 1:02d}.png"
        create_scene_image(title, scene, index, frame)
        duration = max(2.0, audio_duration * scene_weights[index] / total_weight)
        entries.append((frame, duration))
    concat = work / "concat.txt"
    lines = []
    for frame, duration in entries:
        safe = str(frame.resolve()).replace("\\", "/").replace("'", "'\\''")
        lines.extend([f"file '{safe}'", f"duration {duration}"])
    lines.append(f"file '{str(entries[-1][0].resolve()).replace(chr(92), '/')}'")
    concat.write_text("\n".join(lines), encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = EXPORT_DIR / f"blocktales_{project_id}_{stamp}.mp4"
    command = [
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-i", str(audio), "-vf", "zoompan=z='min(zoom+0.00025,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    if result.returncode != 0:
        raise RuntimeError("FFmpeg render failed: " + (result.stderr[-1200:] or "unknown error"))
    return {
        "video_path": str(output),
        "file_name": output.name,
        "size_bytes": output.stat().st_size,
        "width": WIDTH, "height": HEIGHT, "fps": 30,
        "voice": "Windows SAPI",
    }
