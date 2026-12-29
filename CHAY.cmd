@echo off
setlocal
cd /d "%~dp0"
set "P=runtime\python.exe"
if not exist "%P%" set "P=.venv\Scripts\python.exe"
if not exist "%P%" (
 echo Khong tim thay Python. Xem README.md hoac giai nen tron goi Vvoice-Windows.zip.
 pause
 exit /b 1
)
echo Vvoice - Giu cua so nay mo. Ctrl+C de dung.
"%P%" -X utf8 -B -c "import sys,runpy,os; sys.path.insert(0,os.getcwd());runpy.run_path('vvoice.py',run_name='__main__')"
if errorlevel 1 pause
