from __future__ import annotations

"""Lightweight 2.5D Roblox-style scene renderer.

Produces original, locally rendered animated scene keyframes. It does not launch
Roblox Studio, require a GPU, or download third-party assets.
"""

import math
import re
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 720, 1280
PALETTES = {
    "rook": ((30, 32, 38), (224, 216, 202), (232, 232, 225), (190, 55, 64)),
    "milo": ((34, 133, 137), (181, 124, 82), (92, 57, 39), (230, 231, 218)),
    "jayden": ((168, 49, 55), (198, 157, 126), (37, 31, 29), (25, 25, 28)),
    "reed": ((58, 94, 145), (199, 163, 139), (42, 37, 39), (45, 49, 57)),
    "default": ((68, 91, 116), (199, 157, 122), (67, 49, 40), (31, 35, 42)),
}


def _font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                pass
    return ImageFont.load_default()


def _kind(scene: dict[str, Any]) -> str:
    text = (str(scene.get("location", "")) + " " + str(scene.get("action", scene.get("visual", "")))).lower()
    if any(word in text for word in ("classroom", "school", "corridor", "canteen", "staff room", "locker")):
        return "school"
    if any(word in text for word in ("bedroom", "home", "kitchen", "living room", "desk")):
        return "home"
    if any(word in text for word in ("forest", "woods", "tree", "park")):
        return "forest"
    if any(word in text for word in ("basement", "underground", "secret room", "tunnel")):
        return "basement"
    if any(word in text for word in ("library", "office", "staff")):
        return "library"
    return "town"


def _background(scene: dict[str, Any], frame_index: int) -> Image.Image:
    kind = _kind(scene)
    palettes = {
        "school": ((23, 36, 54), (94, 116, 132), (213, 163, 105)),
        "home": ((37, 37, 57), (117, 93, 104), (232, 173, 117)),
        "forest": ((13, 39, 42), (65, 102, 82), (207, 174, 111)),
        "basement": ((15, 20, 31), (51, 62, 77), (185, 67, 61)),
        "library": ((27, 34, 46), (99, 93, 83), (220, 183, 126)),
        "town": ((24, 39, 58), (92, 116, 137), (226, 159, 105)),
    }
    top, horizon, accent = palettes[kind]
    image = Image.new("RGB", (WIDTH, HEIGHT), top)
    draw = ImageDraw.Draw(image)
    for y in range(0, 920, 4):
        t = y / 920
        color = tuple(round(top[c] * (1 - t) + horizon[c] * t) for c in range(3))
        draw.rectangle((0, y, WIDTH, y + 4), fill=color)

    # Distant architecture is varied by location, not a repeated generic skyline.
    if kind == "school":
        draw.rectangle((0, 250, WIDTH, 850), fill=(67, 77, 87))
        for x in range(-20, WIDTH, 180):
            draw.rectangle((x, 300, x + 145, 820), fill=(91, 101, 111), outline=(34, 43, 53), width=5)
            draw.rectangle((x + 20, 335, x + 125, 490), fill=(34, 55, 73), outline=(150, 157, 157), width=5)
            draw.rectangle((x + 20, 540, x + 125, 790), fill=(117, 82, 57), outline=(35, 36, 39), width=5)
        draw.rectangle((0, 830, WIDTH, 960), fill=(54, 57, 59))
        for x in range(30, WIDTH, 110):
            draw.rectangle((x, 790, x + 70, 845), fill=(124, 89, 61))
    elif kind in ("home", "library"):
        draw.rectangle((0, 300, WIDTH, 850), fill=(79, 70, 72))
        draw.rectangle((65, 360, 290, 640), fill=(30, 52, 72), outline=(191, 174, 144), width=12)
        draw.line((177, 360, 177, 640), fill=(191, 174, 144), width=7)
        for x in (390, 510):
            draw.rectangle((x, 430, x + 70, 790), fill=(89, 58, 43))
            for y in range(455, 760, 65):
                draw.line((x + 8, y, x + 62, y), fill=(180, 132, 75), width=5)
    elif kind == "forest":
        draw.rectangle((0, 730, WIDTH, 970), fill=(34, 61, 47))
        for i, x in enumerate(range(-50, 800, 125)):
            h = 230 + (i * 71 % 190)
            draw.rectangle((x + 35, 450, x + 80, 900), fill=(54, 43, 35))
            draw.polygon([(x - 30, 540), (x + 58, 260 - h // 3), (x + 145, 540)], fill=(24, 68 + i % 3 * 8, 52))
            draw.polygon([(x - 15, 650), (x + 58, 390), (x + 130, 650)], fill=(30, 83, 60))
    elif kind == "basement":
        draw.rectangle((0, 260, WIDTH, 920), fill=(42, 48, 56))
        for x in range(0, WIDTH, 100):
            draw.line((x, 260, x, 920), fill=(61, 68, 74), width=5)
        for y in range(300, 920, 90):
            draw.line((0, y, WIDTH, y), fill=(61, 68, 74), width=4)
        draw.rectangle((255, 370, 470, 880), fill=(19, 23, 29), outline=(133, 91, 62), width=12)
        draw.ellipse((430, 620, 451, 641), fill=accent)
    else:
        for i, x in enumerate(range(-35, WIDTH, 105)):
            h = 190 + (i * 53 % 250)
            draw.rectangle((x, 750 - h, x + 88, 850), fill=(48 + i % 3 * 7, 58, 72))
            draw.polygon([(x, 750 - h), (x + 18, 730 - h), (x + 105, 730 - h), (x + 88, 750 - h)], fill=(78, 83, 91))
            for wy in range(770 - h, 730, 48):
                draw.rectangle((x + 18, wy, x + 34, wy + 23), fill=accent)
        draw.rectangle((0, 850, WIDTH, 960), fill=(38, 43, 50))

    # Floor perspective and depth lines.
    draw.polygon([(0, 850), (WIDTH, 850), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(35, 40, 47))
    for x in range(-500, 1300, 120):
        draw.line((WIDTH // 2, 850, x, HEIGHT), fill=(61, 69, 76), width=2)
    for y in (930, 1040, 1160):
        draw.line((0, y, WIDTH, y), fill=(53, 61, 68), width=2)

    # Soft practical lights and vignette-like top/bottom framing.
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((480, 100, 690, 310), fill=(*accent, 34))
    image = Image.alpha_composite(image.convert("RGBA"), glow).convert("RGB")
    return image


def _actor(draw: ImageDraw.ImageDraw, cx: int, ground: int, name: str, action: str, phase: float, scale: float = 1.0):
    key = name.lower()
    shirt, skin, hair, pants = PALETTES.get(key, PALETTES["default"])
    movement = math.sin(phase * math.tau)
    stride = int(movement * 17 * scale) if any(x in action.lower() for x in ("run", "walk", "rush", "search")) else int(movement * 3 * scale)
    lift = int(abs(movement) * 12 * scale) if "jump" in action.lower() else 0
    x = cx + int(movement * 7 * scale)
    s = scale
    outline = (17, 20, 24)
    # Block avatar silhouette: legs, shoes, torso, articulated arms, square head.
    draw.polygon([(x - 28*s, ground - 120*s), (x - 5*s, ground - 120*s), (x - 12*s + stride, ground - 10*s - lift), (x - 38*s + stride, ground - 10*s - lift)], fill=pants, outline=outline)
    draw.polygon([(x + 5*s, ground - 120*s), (x + 28*s, ground - 120*s), (x + 38*s - stride, ground - 10*s - lift), (x + 12*s - stride, ground - 10*s - lift)], fill=pants, outline=outline)
    draw.rounded_rectangle((x - 44*s + stride, ground - 20*s - lift, x - 5*s + stride, ground + 2*s - lift), radius=max(2, int(5*s)), fill=(232, 231, 220), outline=outline, width=max(1, int(2*s)))
    draw.rounded_rectangle((x + 5*s - stride, ground - 20*s - lift, x + 44*s - stride, ground + 2*s - lift), radius=max(2, int(5*s)), fill=(232, 231, 220), outline=outline, width=max(1, int(2*s)))
    draw.rectangle((x - 38*s, ground - 235*s, x + 38*s, ground - 112*s - lift), fill=shirt, outline=outline, width=max(1, int(3*s)))
    arm_swing = int(movement * 24*s) if stride else int(math.sin(phase*math.tau) * 8*s)
    draw.polygon([(x - 38*s, ground - 225*s), (x - 59*s, ground - 211*s), (x - 75*s, ground - 135*s + arm_swing), (x - 55*s, ground - 128*s + arm_swing), (x - 28*s, ground - 190*s)], fill=shirt, outline=outline)
    draw.polygon([(x + 38*s, ground - 225*s), (x + 59*s, ground - 211*s), (x + 75*s, ground - 135*s - arm_swing), (x + 55*s, ground - 128*s - arm_swing), (x + 28*s, ground - 190*s)], fill=shirt, outline=outline)
    draw.rectangle((x - 15*s, ground - 274*s, x + 15*s, ground - 232*s), fill=skin, outline=outline, width=max(1, int(2*s)))
    draw.rectangle((x - 43*s, ground - 365*s, x + 43*s, ground - 270*s), fill=skin, outline=outline, width=max(1, int(3*s)))
    draw.rectangle((x - 47*s, ground - 342*s, x - 40*s, ground - 306*s), fill=skin)
    draw.rectangle((x + 40*s, ground - 342*s, x + 47*s, ground - 306*s), fill=skin)
    draw.rectangle((x - 45*s, ground - 374*s, x + 45*s, ground - 355*s), fill=hair)
    draw.rectangle((x - 45*s, ground - 355*s, x - 25*s, ground - 327*s), fill=hair)
    draw.rectangle((x + 22*s, ground - 355*s, x + 45*s, ground - 327*s), fill=hair)
    eye_y = ground - 328*s
    eye_color = (250, 247, 238) if "shock" in action.lower() or "surpris" in action.lower() else outline
    draw.ellipse((x - 27*s, eye_y, x - 14*s, eye_y + 17*s), fill=eye_color)
    draw.ellipse((x + 14*s, eye_y, x + 27*s, eye_y + 17*s), fill=eye_color)
    if "shock" in action.lower() or "surpris" in action.lower():
        draw.ellipse((x - 9*s, ground - 300*s, x + 9*s, ground - 280*s), fill=(75, 35, 34))
    else:
        draw.line((x - 10*s, ground - 292*s, x + 10*s, ground - 292*s), fill=outline, width=max(1, int(3*s)))
    return (x - int(55*s), ground - int(390*s), x + int(55*s), ground - int(270*s))


def _fit_caption(draw: ImageDraw.ImageDraw, text: str):
    words = re.findall(r"\S+", text)
    lines, line = [], ""
    font = _font(26, True)
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] > 630 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines[-3:]


def render_keyframe(title: str, scene: dict[str, Any], scene_index: int, frame_index: int, frame_count: int, output: Path) -> None:
    """Render one cinematic frame with scene-specific set dressing and animated cast."""
    image = _background(scene, frame_index)
    draw = ImageDraw.Draw(image)
    phase = frame_index / max(1, frame_count - 1)
    action = str(scene.get("action", scene.get("visual", "talking")))
    cast = scene.get("cast") if isinstance(scene.get("cast"), list) else []
    cast_by_id = {str(c.get("id")): c for c in cast if isinstance(c, dict) and c.get("id")}
    actor_ids = scene.get("characters") if isinstance(scene.get("characters"), list) else []
    if not actor_ids:
        actor_ids = list(cast_by_id)[:2] or ["BT-001"]
    actor_ids = actor_ids[:3]
    name_map = {str(c.get("id")): str(c.get("name", c.get("id", "Character"))) for c in cast if isinstance(c, dict)}
    centers = {1: [360], 2: [250, 475], 3: [160, 360, 560]}[len(actor_ids)]
    # Small lateral drift creates parallax-like blocking without expensive full 3D.
    for actor_index, actor_id in enumerate(actor_ids):
        name = name_map.get(str(actor_id), str(actor_id)).lower()
        actor_action = action
        if actor_index > 0 and any(word in action.lower() for word in ("argue", "accuse", "confront", "point")):
            actor_action = "surprised reaction"
        _actor(draw, centers[actor_index] + int(math.sin(phase * math.tau + actor_index) * 24),
               900 + actor_index * 8, name, actor_action, phase + actor_index * .22,
               1.0 if len(actor_ids) < 3 else .82)

    # Scene slate and a story-specific location label.
    draw.rectangle((0, 0, WIDTH, 84), fill=(10, 14, 20, 225))
    draw.text((35, 26), f"BLOCKTALES  /  {str(scene.get('location', 'BLOCKTOWN')).upper()[:44]}", font=_font(17, True), fill=(226, 222, 213))
    draw.rectangle((0, 84, WIDTH, 89), fill=(196, 59, 67))
    # Caption plate remains in a safe lower-third zone.
    caption = str(scene.get("narration", "")).strip()
    lines = _fit_caption(draw, caption)
    plate = (28, 1010, 692, 1215)
    draw.rounded_rectangle(plate, radius=18, fill=(9, 12, 17, 225), outline=(110, 115, 119, 140), width=2)
    y = 1040
    for line in lines:
        draw.text((54, y), line, font=_font(26, True), fill=(250, 247, 239), stroke_width=1, stroke_fill=(10, 12, 15))
        y += 43
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)
