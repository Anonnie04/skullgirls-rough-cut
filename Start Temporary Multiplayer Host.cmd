@echo off
python -u "%~dp0scripts\netplay_host.py" %*
if errorlevel 1 pause
