@echo off
cd /d "%~dp0"
python -m pip install "keyring>=25,<26"
if errorlevel 1 goto end
cd /d "%~dp0src"
python setup_key.py
:end
pause
