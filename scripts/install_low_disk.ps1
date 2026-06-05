# Low-disk install: cache + temp on D: drive, no pip cache
# Run from project root: .\scripts\install_low_disk.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path $PSScriptRoot -Parent
Set-Location $ProjectRoot

# Use D: for pip cache and temp (C: often full on Windows)
$env:PIP_CACHE_DIR = "D:\bdf-pip-cache"
$env:TEMP = "D:\bdf-temp"
$env:TMP = "D:\bdf-temp"
New-Item -ItemType Directory -Force -Path $env:PIP_CACHE_DIR, $env:TEMP | Out-Null

Write-Host "PIP_CACHE_DIR=$env:PIP_CACHE_DIR" -ForegroundColor Cyan
Write-Host "TEMP=$env:TEMP" -ForegroundColor Cyan

# Remove broken partial venv if present
if (Test-Path ".venv") {
    Write-Host "Removing incomplete .venv ..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force ".venv"
}

python -m venv .venv
& ".venv\Scripts\Activate.ps1"

python -m pip install --upgrade pip
pip install --no-cache-dir -r requirements.txt

Write-Host ""
Write-Host "Done. Start app with:" -ForegroundColor Green
Write-Host "  .venv\Scripts\activate" 
Write-Host "  python -m streamlit run streamlit_app.py"
