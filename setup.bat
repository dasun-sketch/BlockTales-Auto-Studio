@echo off
setlocal
cd /d "%~dp0"
echo.
echo  BLOCKTALES AUTO STUDIO - FIRST TIME SETUP
echo  =========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher was not found. Install Python 3.10 or newer.
  pause
  exit /b 1
)
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. Install Node.js 18 or newer.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python environment...
  py -m venv .venv
  if errorlevel 1 goto failed
)
call ".venv\Scripts\activate.bat"
if not exist ".env" copy ".env.example" ".env" >nul
echo Created .env from .env.example. Add your optional OpenRouter key there.
echo Installing backend dependencies...
python -m pip install --upgrade pip
if errorlevel 1 goto failed
pip install -r requirements.txt
if errorlevel 1 goto failed
echo Installing frontend dependencies...
cd frontend
call npm install
if errorlevel 1 goto failed
cd ..
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo WARNING: FFmpeg was not found. Story and editing screens will work, but MP4 rendering needs FFmpeg on PATH.
) else (
  echo FFmpeg detected.
)
echo.
echo Setup complete. Run start_studio.bat to launch BlockTales.
pause
exit /b 0

:failed
echo.
echo Setup failed. Read the error above, fix the missing dependency, and run setup.bat again.
pause
exit /b 1
