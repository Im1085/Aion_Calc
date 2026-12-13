@echo off
title A2 Stat Grabber
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Get it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then run this again.
  pause
  exit /b 1
)
py -c "import mss, numpy, pyperclip, rapidocr_onnxruntime" >nul 2>nul
if errorlevel 1 (
  echo First run: installing mss, numpy, pyperclip and rapidocr_onnxruntime...
  py -m pip install --user mss numpy pyperclip rapidocr_onnxruntime
)
py a2grab.py %*
pause
