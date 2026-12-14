@echo off
title Lesson Voices
cd /d "%~dp0"
echo.
echo   =============================================
echo      Lesson Voices  -  starting, please wait...
echo   =============================================
echo.

rem --- 1. Get "uv", a small helper that installs Python for us (first time only)
set "UV=%USERPROFILE%\.local\bin\uv.exe"
where uv >nul 2>nul && set "UV=uv"
if not "%UV%"=="uv" if not exist "%UV%" (
    echo   First time setup: installing the helper. This takes about a minute.
    powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
)
if not "%UV%"=="uv" if not exist "%UV%" (
    echo.
    echo   Sorry, the setup could not finish. Please check your internet
    echo   connection and double-click this file again.
    pause
    exit /b 1
)

rem --- 2. Start the app. The first start also downloads what it needs.
echo   Getting everything ready. The first start can take a few minutes...
echo.
"%UV%" run --quiet --no-dev --python 3.12 app.py
if errorlevel 1 (
    echo.
    echo   Something went wrong. Take a photo of this window and send it
    echo   to the person who shared the app with you.
    pause
)
