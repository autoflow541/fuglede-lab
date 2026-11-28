@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
title Fuglede Lab - N360 billion-trial research
color 0A
echo.
echo ==========================================
echo   FUGLEDE LAB - N360 - ONE BILLION SAMPLES
echo ==========================================
echo.
if not exist "gpu\screen.py" goto missingfiles
where node >nul 2>&1
if errorlevel 1 goto missingnode
node -e "if(+process.versions.node.split('.')[0] < 18)process.exit(1)"
if errorlevel 1 goto missingnode
set "VENV=.venv-gpu\Scripts\python.exe"
if exist "%VENV%" goto checkenv
where py >nul 2>&1
if not errorlevel 1 goto usepy
where python >nul 2>&1
if errorlevel 1 goto missingpython
python -m venv .venv-gpu
if errorlevel 1 goto failure
goto checkenv
:usepy
py -3 -m venv .venv-gpu
if errorlevel 1 goto failure
:checkenv
"%VENV%" -c "import cupy; assert cupy.cuda.runtime.getDeviceCount() > 0" >nul 2>&1
if not errorlevel 1 goto testgpu
echo This first run requires CuPy and NVIDIA CUDA 12 libraries.
echo These packages will be installed into this project's private Python environment.
echo Internet access and a current NVIDIA graphics driver are required.
choice /c YN /m "Install the required GPU packages now"
if errorlevel 2 goto cancelled
"%VENV%" -m pip install -r gpu\requirements.txt
if errorlevel 1 goto failure
:testgpu
echo.
echo Checking NVIDIA GPU...
where nvidia-smi >nul 2>&1
if not errorlevel 1 nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
"%VENV%" -c "import cupy as cp; print('Detected CUDA GPU:', cp.cuda.runtime.getDeviceProperties(0)['name'])"
if errorlevel 1 goto failure
echo.
echo Stage 1 - 4,000 targeted validation patterns...
"%VENV%" gpu\n360_big.py --backend cuda --count 4000 --batch-size 100 --seed 20261204 --output gpu-n360-billion-validation.json
if errorlevel 1 goto failure
echo.
echo Stage 2 - 1,000,000,000 focused patterns; automatic checkpoint every 20 seconds...
"%VENV%" gpu\n360_big.py --backend cuda --count 1000000000 --batch-size 4096 --seed 20261203 --output gpu-n360-billion.json --resume
if errorlevel 1 goto failure
echo.
"%VENV%" -c "import json; r=json.load(open('gpu-n360-billion.json')); print('Finished:', format(r['generated'],','), 'of', format(r['requested'],','), '| Counterexamples:', len(r['counterexamples']), '| Unresolved:', r['inconclusive']); print('COMPLETE' if r['completed_requested'] else 'Candidate found or checkpoint saved - not a completed billion-trial run')"
echo Send gpu-n360-billion.json back to ChatGPT.
echo Both reports are in this folder.
start "" "%~dp0"
pause
exit /b 0
:missingfiles
echo ERROR: Extract the whole ZIP before running this file.
goto failure
:missingnode
echo ERROR: Node.js 18 or newer is required. Install LTS from https://nodejs.org/ and run again.
goto failure
:missingpython
echo ERROR: Python is required. Install Python 3.12 from https://www.python.org/downloads/ and run again.
goto failure
:cancelled
echo Setup cancelled. No research job was started.
pause
exit /b 0
:failure
echo.
echo The GPU test could not complete. Send a screenshot of this window to ChatGPT.
echo If CUDA cannot start, update the NVIDIA driver from https://www.nvidia.com/drivers/.
pause
exit /b 1
