@echo off
cd /d "%~dp0"
python -m pip install -q websockets
python injector.py
pause
