from __future__ import annotations

import subprocess
import wave
from datetime import datetime
from pathlib import Path

from backend.media_engine import EXPORT_DIR, WORK_DIR, find_ffmpeg, synthesize_voice


def _stamp(seconds: float) -> str:
    millis = max(0, int(round(seconds * 1000)))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def _caption_chunks(text: str, max_chars: int = 40) -> list[str]:
    words = str(text or "").split()
    chunks, current = [], []
    for word in words:
        candidate = " ".join(current + [word])
        if len(candidate) > max_chars and current:
            chunks.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        chunks.append(" ".join(current))
    return chunks


def finalize_roblox_capture(project_id: int, raw_video: Path, scenes: list[dict],
                            narration: str, voice_id: str = "", voice_rate: int = 172,
                            voice_volume: float = 0.95) -> dict:
    """Mix generated narration and scene-synced subtitles onto a captured Roblox MP4."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and add it to PATH.")
    if not raw_video.is_file() or raw_video.stat().st_size < 4096:
        raise RuntimeError("The uploaded Roblox capture is missing or empty.")
    if not narration.strip() or not scenes:
        raise RuntimeError("A saved narration and scene list are required.")

    work = WORK_DIR / f"roblox_{project_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    work.mkdir(parents=True, exist_ok=True)
    audio = work / "narration.wav"
    synthesize_voice(narration, audio, voice_id, voice_rate, voice_volume)
    with wave.open(str(audio), "rb") as wav:
        audio_duration = wav.getnframes() / max(1, wav.getframerate())
    if audio_duration <= 0:
        raise RuntimeError("Narration audio is empty.")

    weights = [max(1, len(str(scene.get("narration", "")).split())) for scene in scenes]
    total = sum(weights) or len(scenes)
    cursor = 0.0
    subtitle_lines = []
    for scene, weight in zip(scenes, weights):
        scene_duration = audio_duration * weight / total
        chunks = _caption_chunks(scene.get("narration", ""))
        chunk_weights = [max(1, len(x.split())) for x in chunks]
        chunk_total = sum(chunk_weights) or 1
        local = cursor
        for caption, chunk_weight in zip(chunks, chunk_weights):
            end = min(audio_duration, local + scene_duration * chunk_weight / chunk_total)
            subtitle_lines.extend([str(len(subtitle_lines) // 4 + 1), f"{_stamp(local)} --> {_stamp(end)}", caption, ""])
            local = end
        cursor += scene_duration

    srt = work / "captions.srt"
    srt.write_text("\n".join(subtitle_lines), encoding="utf-8-sig")
    subtitle_path = srt.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")
    vf = ("scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
          "fps=30,setsar=1,subtitles=filename='" + subtitle_path +
          "':force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,"
          "OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=110'")
    output = EXPORT_DIR / f"blocktales_roblox_{project_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    log = work / "ffmpeg.log"
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_video),
               "-i", str(audio), "-vf", vf, "-map", "0:v:0", "-map", "1:a:0",
               "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
               "-shortest", "-movflags", "+faststart", str(output)]
    with log.open("w", encoding="utf-8", errors="replace") as handle:
        result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=handle, timeout=900)
    if result.returncode or not output.is_file() or output.stat().st_size < 4096:
        raise RuntimeError("Roblox video finishing failed: " + log.read_text(encoding="utf-8", errors="replace")[-1800:])
    return {"video_path": str(output), "file_name": output.name, "size_bytes": output.stat().st_size,
            "width": 720, "height": 1280, "fps": 30, "duration_seconds": round(audio_duration, 2),
            "voice": voice_id or "Windows SAPI (system default)"}
