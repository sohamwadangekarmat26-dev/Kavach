@echo off
cd /d "%~dp0src"
python run_v8_challenges.py
if errorlevel 1 goto end
python collect_evaluation.py
:end
pause
