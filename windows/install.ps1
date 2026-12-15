$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python setup failed. Install Python 3.11 or newer.' }
& .\.venv\Scripts\python.exe -m pip install -e '.[voice,dev]'
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& .\.venv\Scripts\python.exe -m freefall.cli doctor
& .\.venv\Scripts\python.exe windows\launcher.py
