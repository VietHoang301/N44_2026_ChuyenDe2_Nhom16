@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe web_demo.py || goto fail
exit /b 0
:fail
echo Setup or demo failed. See the error above.
pause
exit /b 1
