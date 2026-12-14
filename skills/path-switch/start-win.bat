@echo off
setlocal
set "DIR=%~dp0"
set "URL=http://127.0.0.1:18421"

start "" /B pythonw "%DIR%server.py" 2>nul
if errorlevel 1 (
  start "" /B python "%DIR%server.py"
)

timeout /t 1 /nobreak >nul
start "" "%URL%"
