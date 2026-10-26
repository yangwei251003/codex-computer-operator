@echo off
python -X utf8 "%~dp0operator_state.py" stop
if errorlevel 1 exit /b 1
