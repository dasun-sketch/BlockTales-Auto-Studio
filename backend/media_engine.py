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

from backend.database import ROOT_DIR, get_connection


EXPORT_DIR = ROOT_DIR / "exports"
FOOTAGE_DIR = ROOT_DIR / "assets" / "footage"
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


def _caption_chunks(text: str, max_words: int = 6) -> list[str]:
    words = (text or "").split()
    return [" ".join(words[index:index + max_words]) for index in range(0, len(words), max_words)]


def _split_narration_by_scene(narration: str, scene_weights: list[int]) -> list[str]:
    words = (narration or "").split()
    if not scene_weights:
        return []
    if not words:
        return ["" for _ in scene_weights]
    total_weight = max(1, sum(max(1, weight) for weight in scene_weights))
    result = []
    cursor = 0
    for index, weight in enumerate(scene_weights):
        if index == len(scene_weights) - 1:
            end = len(words)
        else:
            count = max(1, round(len(words) * max(1, weight) / total_weight))
            end = min(len(words), cursor + count)
        result.append(" ".join(words[cursor:end]))
        cursor = end
    if cursor < len(words):
        result[-1] = (result[-1] + " " + " ".join(words[cursor:])).strip()
    return result


def _draw_caption(source: Path, caption: str, output: Path) -> Path:
    """Burn one high-contrast, lower-third caption into a frame."""
    with Image.open(source) as opened:
        base = opened.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = _font(34, bold=True)
    wrapped = textwrap.fill(caption.strip(), width=28)
    bounds = draw.multiline_textbbox(
        (0, 0), wrapped, font=font, spacing=6, align="center", stroke_width=2
    )
    text_width = bounds[2] - bounds[0]
    text_height = bounds[3] - bounds[1]
    pad_x, pad_y = 24, 15
    box_width = min(WIDTH - 56, text_width + pad_x * 2)
    box_height = text_height + pad_y * 2
    left = (WIDTH - box_width) // 2
    top = 1000 - box_height // 2
    draw.rounded_rectangle(
        (left, top, left + box_width, top + box_height),
        radius=18, fill=(0, 0, 0, 178)
    )
    draw.multiline_text(
        (WIDTH // 2, top + box_height // 2), wrapped, font=font,
        fill=(255, 255, 255, 255), anchor="mm", align="center", spacing=6,
        stroke_width=2, stroke_fill=(0, 0, 0, 230)
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(base, overlay).convert("RGB").save(output, quality=91)
    return output




def _draw_rook(draw: ImageDraw.ImageDraw, cx: int, ground: int, pose: str = "idle"):
    """Procedural ROOK stand-in with a stable silhouette and beat-specific poses."""
    outline = (17, 19, 22)
    hoodie = (25, 27, 31)
    hoodie_light = (43, 46, 52)
    pants = (48, 50, 55)
    skin = (224, 215, 200)
    hair = (235, 235, 229)
    hair_shadow = (174, 180, 183)
    crimson = (194, 54, 63)
    shoe = (239, 238, 230)

    draw.ellipse((cx - 105, ground - 18, cx + 105, ground + 13), fill=(14, 17, 21))
    # Trouser legs and sneakers.
    draw.polygon([(cx - 55, ground - 105), (cx - 8, ground - 105), (cx - 12, ground - 17),
                  (cx - 73, ground - 17)], fill=pants, outline=outline)
    draw.polygon([(cx + 8, ground - 105), (cx + 55, ground - 105), (cx + 73, ground - 17),
                  (cx + 12, ground - 17)], fill=pants, outline=outline)
    draw.line((cx - 36, ground - 91, cx - 39, ground - 33), fill=(83, 86, 91), width=3)
    draw.line((cx + 35, ground - 91, cx + 39, ground - 33), fill=(83, 86, 91), width=3)
    draw.rounded_rectangle((cx - 83, ground - 31, cx - 7, ground + 2), radius=8, fill=shoe, outline=outline, width=4)
    draw.rounded_rectangle((cx + 7, ground - 31, cx + 83, ground + 2), radius=8, fill=shoe, outline=outline, width=4)
    draw.line((cx - 69, ground - 12, cx - 21, ground - 12), fill=(163, 164, 159), width=3)
    draw.line((cx + 21, ground - 12, cx + 69, ground - 12), fill=(163, 164, 159), width=3)

    # Arms change pose to match the emotional beat, while the body identity stays fixed.
    if pose == "surprised":
        left_arm = [(cx - 58, ground - 245), (cx - 93, ground - 260), (cx - 129, ground - 355),
                    (cx - 105, ground - 368), (cx - 62, ground - 300)]
        right_arm = [(cx + 58, ground - 245), (cx + 93, ground - 260), (cx + 129, ground - 355),
                     (cx + 105, ground - 368), (cx + 62, ground - 300)]
        left_hand = (cx - 139, ground - 386, cx - 103, ground - 350)
        right_hand = (cx + 103, ground - 386, cx + 139, ground - 350)
    elif pose == "angry":
        left_arm = [(cx - 58, ground - 240), (cx - 92, ground - 225), (cx - 112, ground - 290),
                    (cx - 85, ground - 315), (cx - 62, ground - 285)]
        right_arm = [(cx + 58, ground - 240), (cx + 92, ground - 225), (cx + 112, ground - 290),
                     (cx + 85, ground - 315), (cx + 62, ground - 285)]
        left_hand = (cx - 117, ground - 320, cx - 80, ground - 283)
        right_hand = (cx + 80, ground - 320, cx + 117, ground - 283)
    elif pose == "happy":
        left_arm = [(cx - 58, ground - 245), (cx - 91, ground - 250), (cx - 135, ground - 300),
                    (cx - 115, ground - 326), (cx - 60, ground - 285)]
        right_arm = [(cx + 58, ground - 245), (cx + 91, ground - 250), (cx + 135, ground - 300),
                     (cx + 115, ground - 326), (cx + 60, ground - 285)]
        left_hand = (cx - 145, ground - 337, cx - 111, ground - 303)
        right_hand = (cx + 111, ground - 337, cx + 145, ground - 303)
    else:
        left_arm = [(cx - 57, ground - 245), (cx - 91, ground - 224), (cx - 105, ground - 105),
                    (cx - 78, ground - 94), (cx - 55, ground - 160)]
        right_arm = [(cx + 57, ground - 245), (cx + 91, ground - 224), (cx + 105, ground - 105),
                     (cx + 78, ground - 94), (cx + 55, ground - 160)]
        left_hand = (cx - 105, ground - 112, cx - 75, ground - 80)
        right_hand = (cx + 75, ground - 112, cx + 105, ground - 80)
    draw.polygon(left_arm, fill=hoodie, outline=outline)
    draw.polygon(right_arm, fill=hoodie, outline=outline)
    draw.ellipse(left_hand, fill=skin, outline=outline, width=3)
    draw.ellipse(right_hand, fill=skin, outline=outline, width=3)

    # Hoodie torso, hood, pocket and crimson chest emblem.
    draw.polygon([(cx - 53, ground - 260), (cx - 35, ground - 285), (cx + 35, ground - 285),
                  (cx + 53, ground - 260), (cx + 63, ground - 105), (cx - 63, ground - 105)],
                 fill=hoodie, outline=outline)
    draw.polygon([(cx - 54, ground - 250), (cx - 43, ground - 130), (cx - 28, ground - 115),
                  (cx - 33, ground - 245)], fill=hoodie_light)
    draw.rounded_rectangle((cx - 29, ground - 160, cx + 29, ground - 129), radius=7,
                           fill=(33, 35, 40), outline=(74, 76, 80), width=2)
    draw.line((cx - 13, ground - 268, cx - 4, ground - 225), fill=(153, 153, 149), width=3)
    draw.line((cx + 13, ground - 268, cx + 4, ground - 225), fill=(153, 153, 149), width=3)
    draw.polygon([(cx - 12, ground - 244), (cx, ground - 255), (cx + 12, ground - 244),
                  (cx + 7, ground - 228), (cx - 7, ground - 228)], fill=crimson)

    # Neck and square face with expressive eyes.
    draw.rectangle((cx - 19, ground - 294, cx + 19, ground - 267), fill=skin, outline=outline, width=3)
    draw.rounded_rectangle((cx - 59, ground - 390, cx + 59, ground - 285), radius=13,
                           fill=skin, outline=outline, width=4)
    draw.rectangle((cx - 64, ground - 352, cx - 55, ground - 322), fill=skin, outline=outline, width=2)
    draw.rectangle((cx + 55, ground - 352, cx + 64, ground - 322), fill=skin, outline=outline, width=2)
    if pose == "angry":
        draw.line((cx - 39, ground - 354, cx - 13, ground - 347), fill=outline, width=5)
        draw.line((cx + 13, ground - 347, cx + 39, ground - 354), fill=outline, width=5)
        draw.ellipse((cx - 32, ground - 341, cx - 18, ground - 321), fill=(25, 27, 30))
        draw.ellipse((cx + 18, ground - 341, cx + 32, ground - 321), fill=(25, 27, 30))
        draw.line((cx - 15, ground - 303, cx + 15, ground - 303), fill=outline, width=4)
    elif pose == "surprised":
        draw.ellipse((cx - 38, ground - 357, cx - 12, ground - 323), fill=(250, 249, 244), outline=outline, width=2)
        draw.ellipse((cx + 12, ground - 357, cx + 38, ground - 323), fill=(250, 249, 244), outline=outline, width=2)
        draw.ellipse((cx - 30, ground - 350, cx - 18, ground - 329), fill=(22, 24, 27))
        draw.ellipse((cx + 18, ground - 350, cx + 30, ground - 329), fill=(22, 24, 27))
        draw.ellipse((cx - 8, ground - 316, cx + 8, ground - 292), fill=(55, 35, 35))
    elif pose == "happy":
        draw.arc((cx - 39, ground - 350, cx - 9, ground - 320), 195, 345, fill=outline, width=4)
        draw.arc((cx + 9, ground - 350, cx + 39, ground - 320), 195, 345, fill=outline, width=4)
        draw.arc((cx - 18, ground - 322, cx + 18, ground - 291), 5, 175, fill=outline, width=4)
    else:
        draw.ellipse((cx - 34, ground - 347, cx - 17, ground - 326), fill=outline)
        draw.ellipse((cx + 17, ground - 347, cx + 34, ground - 326), fill=outline)
        draw.line((cx - 12, ground - 304, cx + 12, ground - 304), fill=outline, width=3)

    # Silver messy hair silhouette and layered highlights.
    draw.polygon([
        (cx - 59, ground - 348), (cx - 72, ground - 401), (cx - 43, ground - 386),
        (cx - 35, ground - 432), (cx - 8, ground - 394), (cx + 10, ground - 438),
        (cx + 27, ground - 393), (cx + 64, ground - 417), (cx + 55, ground - 367),
        (cx + 43, ground - 382), (cx + 31, ground - 363), (cx - 34, ground - 363),
    ], fill=hair, outline=outline)
    draw.line((cx - 43, ground - 393, cx - 32, ground - 416), fill=hair_shadow, width=5)
    draw.line((cx - 8, ground - 394, cx + 1, ground - 417), fill=hair_shadow, width=4)
    draw.line((cx + 29, ground - 393, cx + 47, ground - 405), fill=hair_shadow, width=4)


def create_scene_image(title: str, scene: dict, index: int, output: Path, motion_frame: int = 0) -> None:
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
    rook_candidates = sorted(character_dir.glob(f"{preferred_slot}.*")) or sorted(character_dir.glob("idle.*")) or sorted(character_dir.glob("front.*"))
    rook_used = False
    motion_offsets = [(-4, 0), (0, -5), (4, 0), (0, -2)]
    motion_x, motion_y = motion_offsets[int(motion_frame) % len(motion_offsets)]
    if rook_candidates:
        try:
            rook = Image.open(rook_candidates[0]).convert("RGBA")
            rook.thumbnail((330, 500))
            image.paste(rook, ((WIDTH - rook.width) // 2 + motion_x, 300 + motion_y), rook)
            rook_used = True
        except Exception:
            rook_used = False
    if not rook_used:
        pose = {"HOOK": "surprised", "CONFLICT": "angry", "TURN": "surprised",
                "PAYOFF": "happy", "ENDING": "happy"}.get(beat, "idle")
        _draw_rook(draw, WIDTH // 2 + motion_x, 825 + motion_y, pose)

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



def create_thumbnail(title: str, scene: dict, output: Path) -> None:
    """Create a lightweight 16:9 YouTube thumbnail using the same visual identity as Shorts."""
    width, height = 1280, 720
    top, horizon, accent = (18, 29, 46), (65, 83, 101), (210, 74, 78)
    image = Image.new("RGB", (width, height), top)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / height
        color = tuple(int(top[i] * (1 - t) + horizon[i] * t) for i in range(3))
        draw.line((0, y, width, y), fill=color)
    # Low-cost block skyline and floor provide depth without a 3D renderer.
    blocks = [(0, 390, 160, 720), (150, 300, 300, 720), (285, 420, 430, 720),
              (410, 350, 555, 720), (540, 445, 690, 720), (680, 330, 820, 720),
              (800, 410, 930, 720)]
    for i, (x1, y1, x2, y2) in enumerate(blocks):
        shade = 38 + (i % 3) * 8
        draw.rectangle((x1, y1, x2, y2), fill=(shade, shade + 8, shade + 17))
        draw.polygon([(x1, y1), (x1 + 22, y1 - 18), (x2 + 22, y1 - 18), (x2, y1)], fill=(shade + 18, shade + 24, shade + 31))
        for wx in range(x1 + 18, x2 - 12, 42):
            draw.rectangle((wx, y1 + 30, wx + 13, y1 + 52), fill=(accent[0], accent[1], accent[2]))
    draw.rectangle((0, 0, 14, height), fill=accent)
    # Reuse the creator's approved ROOK art when available; otherwise use the
    # stable built-in stand-in. Keep the character clear of the title safe area.
    character_dir = ROOT_DIR / "assets" / "characters" / "rook"
    pose = str(scene.get("thumbnail_pose", "surprised"))
    rook_candidates = sorted(character_dir.glob(f"{pose}.*")) or sorted(character_dir.glob("idle.*")) or sorted(character_dir.glob("front.*"))
    rook_used = False
    if rook_candidates:
        try:
            rook = Image.open(rook_candidates[0]).convert("RGBA")
            rook.thumbnail((390, 570))
            image.paste(rook, (width - rook.width - 65, height - rook.height - 25), rook)
            rook_used = True
        except Exception:
            rook_used = False
    if not rook_used:
        _draw_rook(draw, 1010, 700, pose)
    draw.rounded_rectangle((54, 58, 360, 105), radius=8, fill=accent)
    draw.text((76, 71), "BLOCKTALES  /  ROOK STORY", font=_font(20, True), fill=(255, 248, 240))
    words = textwrap.wrap(str(title).strip().upper() or "EVERY BLOCK HAS A STORY", width=17)[:3]
    y = 190
    for line in words:
        draw.text((58, y), line, font=_font(68, True), fill=(250, 247, 239), stroke_width=2, stroke_fill=(12, 15, 20))
        y += 82
    hook = textwrap.wrap(str(scene.get("hook", "A STORY YOU DIDN'T EXPECT" )).strip().upper(), width=34)[:1]
    if hook:
        draw.text((62, 490), hook[0], font=_font(23, True), fill=(239, 191, 151))
    draw.text((62, 655), "EVERY BLOCK HAS A STORY.", font=_font(17, True), fill=(190, 197, 202))
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="JPEG", quality=90, optimize=True)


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
    scene_caption_texts = _split_narration_by_scene(narration, scene_weights)
    if not any(scene_caption_texts):
        scene_caption_texts = [scene.get("narration", "") for scene in scenes]
    entries = []
    footage_cache: dict[int, Path] = {}
    caption_cache: dict[tuple[str, str], Path] = {}
    caption_serial = 0

    def append_captioned(frame: Path, frame_duration: float, elapsed: float,
                         duration: float, chunks: list[str]) -> None:
        nonlocal caption_serial
        if chunks:
            chunk_index = min(len(chunks) - 1, int((elapsed / max(duration, 0.01)) * len(chunks)))
            caption = chunks[chunk_index]
            cache_key = (str(frame), caption)
            caption_frame = caption_cache.get(cache_key)
            if caption_frame is None:
                caption_serial += 1
                caption_frame = work / "captioned" / f"caption_{caption_serial:06d}.jpg"
                _draw_caption(frame, caption, caption_frame)
                caption_cache[cache_key] = caption_frame
            entries.append((caption_frame, frame_duration))
        else:
            entries.append((frame, frame_duration))

    for index, scene in enumerate(scenes):
        duration = max(2.0, audio_duration * scene_weights[index] / total_weight)
        caption_chunks = _caption_chunks(scene_caption_texts[index])
        raw_asset_id = scene.get("footage_asset_id")
        if raw_asset_id not in (None, ""):
            try:
                asset_id = int(raw_asset_id)
            except (TypeError, ValueError) as exc:
                raise RuntimeError("A scene has an invalid footage asset selection.") from exc
            if asset_id not in footage_cache:
                with get_connection() as db:
                    asset = db.execute(
                        "SELECT file_path,rights_status FROM footage_assets WHERE id=?", (asset_id,)
                    ).fetchone()
                if asset is None or asset["rights_status"] not in {"owned", "permission", "licensed"}:
                    raise RuntimeError("The selected footage is missing or has not passed its rights review.")
                asset_path = Path(asset["file_path"]).resolve()
                if not asset_path.is_file() or not asset_path.is_relative_to(FOOTAGE_DIR.resolve()):
                    raise RuntimeError("The selected footage file is missing or outside the footage library.")
                footage_cache[asset_id] = asset_path

            # Convert assigned footage to low-cost still frames, then burn captions.
            frames_dir = work / f"scene_{index + 1:02d}_footage"
            shutil.rmtree(frames_dir, ignore_errors=True)
            frames_dir.mkdir(parents=True, exist_ok=True)
            frame_pattern = frames_dir / "frame_%05d.jpg"
            extract = [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(footage_cache[asset_id]),
                "-t", f"{duration:.3f}",
                "-vf", "fps=5,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
                "-q:v", "3", str(frame_pattern),
            ]
            try:
                subprocess.run(extract, check=True, capture_output=True, text=True, timeout=180)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                detail = (getattr(exc, "stderr", "") or str(exc))[-800:]
                raise RuntimeError("Could not prepare the selected gameplay clip: " + detail) from exc
            footage_frames = sorted(frames_dir.glob("frame_*.jpg"))
            if not footage_frames:
                raise RuntimeError("The selected gameplay clip did not produce any usable frames.")
            remaining = duration
            elapsed = 0.0
            for frame in footage_frames:
                if remaining <= 0.001:
                    break
                frame_duration = min(0.20, remaining)
                append_captioned(frame, frame_duration, elapsed, duration, caption_chunks)
                remaining -= frame_duration
                elapsed += frame_duration
            if remaining > 0.001:
                append_captioned(footage_frames[-1], remaining, elapsed, duration, caption_chunks)
        else:
            # Four lightweight character keyframes form a looping idle/breathing sway.
            # Reusing those frames in the concat list avoids repeatedly drawing the
            # scene and keeps memory use low on integrated-graphics laptops.
            keyframes = []
            for motion_frame in range(4):
                frame = work / f"scene_{index + 1:02d}_motion_{motion_frame + 1}.png"
                create_scene_image(title, scene, index, frame, motion_frame=motion_frame)
                keyframes.append(frame)
            remaining = duration
            elapsed = 0.0
            while remaining > 0.001:
                for frame in keyframes:
                    if remaining <= 0.001:
                        break
                    frame_duration = min(0.20, remaining)
                    append_captioned(frame, frame_duration, elapsed, duration, caption_chunks)
                    remaining -= frame_duration
                    elapsed += frame_duration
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
