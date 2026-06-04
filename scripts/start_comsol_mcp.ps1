$ErrorActionPreference = "Stop"

$workspace = Split-Path -Parent $PSScriptRoot
$serverRoot = Join-Path $workspace "COMSOL_Multiphysics_MCP"
$venvPython = Join-Path $serverRoot ".venv\Scripts\python.exe"
$python = if (Test-Path -LiteralPath $venvPython) { $venvPython } else { "python" }

$env:COMSOL_ROOT = "D:\Apps\work\comsol\COMSOL64\Multiphysics"
$env:COMSOL_BIN = Join-Path $env:COMSOL_ROOT "bin\win64\comsol.exe"
$env:COMSOL_MPHSERVER = Join-Path $env:COMSOL_ROOT "bin\win64\comsolmphserver.exe"
$env:JAVA_HOME = Join-Path $env:COMSOL_ROOT "java\win64\jre"
$env:PATH = (Join-Path $env:JAVA_HOME "bin") + ";" + (Join-Path $env:COMSOL_ROOT "bin\win64") + ";" + $env:PATH

if (-not (Test-Path -LiteralPath $serverRoot)) {
    throw "MCP source directory not found: $serverRoot. Run scripts\install_comsol_mcp.ps1 first."
}

Set-Location -LiteralPath $serverRoot
& $python -m src.server
