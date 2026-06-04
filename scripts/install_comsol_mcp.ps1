$ErrorActionPreference = "Stop"

$workspace = Split-Path -Parent $PSScriptRoot
$serverRoot = Join-Path $workspace "COMSOL_Multiphysics_MCP"
$repoUrl = "https://github.com/wjc9011/COMSOL_Multiphysics_MCP.git"

if (-not (Test-Path -LiteralPath $serverRoot)) {
    git clone $repoUrl $serverRoot
}

Set-Location -LiteralPath $serverRoot

if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    python -m venv .venv
}

& ".\.venv\Scripts\python.exe" -m pip install --upgrade pip

if (Test-Path -LiteralPath "requirements.txt") {
    & ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
}
elseif (Test-Path -LiteralPath "pyproject.toml") {
    & ".\.venv\Scripts\python.exe" -m pip install -e .
}
else {
    Write-Warning "No requirements.txt or pyproject.toml found. Install the repository's Python dependencies manually."
}

Write-Host "COMSOL MCP installed at $serverRoot"
Write-Host "Codex launcher: $workspace\scripts\start_comsol_mcp.ps1"
