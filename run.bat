@echo off
setlocal

set PYTHON_BIN=.venv\Scripts\python.exe
if not exist "%PYTHON_BIN%" set PYTHON_BIN=python

if "%~1"=="test" (
    "%PYTHON_BIN%" -m pytest
    exit /b %ERRORLEVEL%
)

"%PYTHON_BIN%" -m src.cli %*
exit /b %ERRORLEVEL%
