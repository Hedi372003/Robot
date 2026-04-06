@echo off
setlocal
cd /d %~dp0

if not exist .env (
  copy /Y .env.example .env >nul
  echo Created .env from .env.example
  echo Edit .env and set ROBOT_SIGNALING_URL to the admin PC IP before continuing.
)

py -3 server.py
