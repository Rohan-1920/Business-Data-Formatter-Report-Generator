param(
    [switch]$Fast,
    [switch]$Full,
    [switch]$Coverage,
    [switch]$Performance
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

function Run-Pytest {
    param([string]$Args)
    Write-Host ">> pytest $Args" -ForegroundColor Cyan
    python -m pytest @Args.Split(' ')
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ($Performance) {
    Run-Pytest "-m performance -v"
    exit 0
}

if ($Coverage) {
    Run-Pytest "--cov=src/business_data_formatter --cov-report=term-missing --cov-report=html -m `"not performance and not slow`""
    exit 0
}

if ($Full) {
    Run-Pytest "-v"
    exit 0
}

# Default: fast CI suite
Run-Pytest "-m `"not performance and not slow`" -q"
