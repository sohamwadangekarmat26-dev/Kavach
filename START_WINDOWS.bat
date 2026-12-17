@echo off
cd /d "%~dp0"
python -c "import requests, streamlit, numpy, keyring" >nul 2>&1
if errorlevel 1 (
    python -m pip install -r requirements.txt
    if errorlevel 1 goto end
)
cd /d "%~dp0src"
python setup_key.py --ensure
if errorlevel 1 goto end
python -m streamlit run app.py --server.address localhost
:end
pause
