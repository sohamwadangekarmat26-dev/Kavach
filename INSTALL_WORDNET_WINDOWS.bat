@echo off
cd /d "%~dp0"
python -m pip install nltk
if errorlevel 1 goto end
python -m nltk.downloader wordnet
:end
pause
