@echo off
setlocal
if not exist "%~dp0runtime\skullgirls-main-menu.exe" (
    echo The human-testing build has not been staged in runtime.
    echo See START HERE.md in this folder.
    pause
    exit /b 1
)
pushd "%~dp0runtime"
start "" "skullgirls-main-menu.exe"
popd
