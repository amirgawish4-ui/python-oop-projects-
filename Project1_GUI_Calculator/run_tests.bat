@echo off
REM Run the unit tests on Windows by double-clicking this file.
cd /d "%~dp0"
python -m unittest discover -s tests -v
pause
