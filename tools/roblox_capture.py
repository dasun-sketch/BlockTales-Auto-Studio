from __future__ import annotations
"""Capture a running Roblox Studio Play Solo client as a vertical MP4."""
import argparse, ctypes, ctypes.wintypes as wintypes, json, os, subprocess, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER32 = ctypes.WinDLL("user32", use_last_error=True) if os.name == "nt" else None

if USER32 is not None:
    # Declare Win32 signatures explicitly: ctypes' default c_int return type can
    # truncate HWND values on 64-bit Windows.
    USER32.IsWindowVisible.argtypes = [wintypes.HWND]
    USER32.IsWindowVisible.restype = wintypes.BOOL
    USER32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    USER32.GetWindowTextLengthW.restype = ctypes.c_int
    USER32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    USER32.GetWindowTextW.restype = ctypes.c_int
    USER32.EnumWindows.argtypes = [ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM), wintypes.LPARAM]
    USER32.EnumWindows.restype = wintypes.BOOL
    USER32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    USER32.ShowWindow.restype = wintypes.BOOL
    USER32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    USER32.SetWindowPos.restype = wintypes.BOOL
    USER32.SetForegroundWindow.argtypes = [wintypes.HWND]
    USER32.SetForegroundWindow.restype = wintypes.BOOL
    USER32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
    USER32.keybd_event.restype = None

def get_manifest(api, project_id):
    req = urllib.request.Request(f"{api.rstrip('/')}/api/roblox/manifest/{project_id}", headers={"Accept":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not read BlockTales manifest: {exc}") from exc

def windows():
    if USER32 is None: raise RuntimeError("Windows only.")
    found = []
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    @callback_type
    def callback(hwnd, _):
        if not USER32.IsWindowVisible(hwnd): return True
        length = USER32.GetWindowTextLengthW(hwnd)
        if length:
            title = ctypes.create_unicode_buffer(length + 1)
            USER32.GetWindowTextW(hwnd, title, length + 1)
            if title.value.strip(): found.append((hwnd, title.value.strip()))
        return True
    USER32.EnumWindows(callback, 0)
    return found

def find_game_window():
    items = [(h,t) for h,t in windows() if "roblox" in t.lower() and "studio" not in t.lower()]
    return items[0] if items else None

def stop_play_solo():
    items = [(h,t) for h,t in windows() if "roblox studio" in t.lower()]
    if not items: return
    USER32.SetForegroundWindow(items[0][0]); time.sleep(.2)
    for key, flags in [(0x10,0),(0x74,0),(0x74,2),(0x10,2)]:
        USER32.keybd_event(key,0,flags,0)

def main():
    p=argparse.ArgumentParser(description="Capture a BlockTales Roblox Play Solo session.")
    p.add_argument("--project-id",type=int,required=True)
    p.add_argument("--api",default="http://127.0.0.1:8000")
    p.add_argument("--ffmpeg",default="ffmpeg")
    p.add_argument("--output",default="")
    p.add_argument("--wait-seconds",type=int,default=180)
    a=p.parse_args()
    if os.name!="nt": raise SystemExit("Windows 10/11 is required.")
    manifest=get_manifest(a.api,a.project_id)
    scenes=manifest.get("scenes") or []
    if not scenes: raise SystemExit("Project has no scenes.")
    duration=sum(max(3,min(18,int(s.get("duration",8)))) for s in scenes)+2
    output=Path(a.output) if a.output else ROOT/"exports"/"roblox"/f"blocktales_{a.project_id}_{int(time.time())}.mp4"
    output.parent.mkdir(parents=True,exist_ok=True)
    try: subprocess.run([a.ffmpeg,"-version"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except (OSError,subprocess.CalledProcessError): raise SystemExit("FFmpeg not found; install it or pass --ffmpeg.")
    print(f"Project: {manifest.get('title',a.project_id)} | Scenes: {len(scenes)} | Target: {duration}s")
    print("Build scenes in Studio, save the place, then press F5 (Play). Waiting for game window...")
    deadline=time.time()+max(15,a.wait_seconds); game=None
    while time.time()<deadline:
        game=find_game_window()
        if game: break
        time.sleep(1)
    if not game: raise SystemExit("Roblox game window not found. Start Play Solo with F5 and retry.")
    hwnd,title=game
    USER32.ShowWindow(hwnd,9)
    USER32.SetWindowPos(hwnd,0,20,20,405,720,0x0040)
    time.sleep(2)
    command=[a.ffmpeg,"-y","-f","gdigrab","-framerate","30","-draw_mouse","0","-i",f"title={title}",
        "-t",str(duration),"-vf","scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1",
        "-an","-c:v","libx264","-preset","ultrafast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    try: subprocess.run(command,check=True)
    except subprocess.CalledProcessError as exc: raise SystemExit(f"FFmpeg capture failed: {exc.returncode}")
    finally: stop_play_solo()
    if not output.is_file() or output.stat().st_size<4096: raise SystemExit("Capture did not produce a valid video.")
    print(f"Raw capture ready: {output}")
    finish_url = f"{a.api.rstrip('/')}/api/projects/{a.project_id}/roblox-capture"
    try:
        response = subprocess.run(
            ["curl.exe", "--fail", "-sS", "-X", "POST", finish_url, "-F", f"file=@{output}"],
            check=True, capture_output=True, text=True, timeout=900,
        )
        finished = json.loads(response.stdout)
        print("Finished Short: " + str(finished.get("download_url", "ready")))
        print("Export: " + str(finished.get("file_name", "")))
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        print(f"Automatic finishing failed: {exc}")
        print("Raw capture is saved. Retry with curl.exe -X POST and -F file=@<capture.mp4>.")
        raise SystemExit(2)
    print("Video-only capture. Add narration and captions in BlockTales before publishing.")

if __name__=="__main__": main()
