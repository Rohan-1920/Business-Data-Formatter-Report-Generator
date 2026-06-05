# Full restart: clear Python cache + start Streamlit fresh
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host "Clearing __pycache__ ..." -ForegroundColor Yellow
Get-ChildItem -Path "src" -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "Starting Streamlit (use Ctrl+C to stop) ..." -ForegroundColor Green
& ".venv\Scripts\python.exe" -m streamlit run streamlit_app.py
