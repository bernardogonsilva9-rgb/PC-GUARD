@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (start "" pyw pc_guard.py) else (
  where pythonw >nul 2>nul
  if %errorlevel%==0 (start "" pythonw pc_guard.py) else (
    echo Python nao encontrado. Instala Python 3 para Windows.
    pause
  )
)
