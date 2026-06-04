$ErrorActionPreference = "Stop"

$workspace = Split-Path -Parent $PSScriptRoot
$targetRoot = Join-Path $workspace "COMSOL_Multiphysics_MCP"
$treePath = Join-Path $workspace "repo_tree.json"

if (-not (Test-Path -LiteralPath $treePath)) {
    $treeUrl = "https://api.github.com/repos/wjc9011/COMSOL_Multiphysics_MCP/git/trees/main?recursive=1"
    curl.exe -L -A "Mozilla/5.0" -H "Accept: application/vnd.github+json" -o $treePath $treeUrl
}

New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null
$tree = Get-Content -LiteralPath $treePath -Raw | ConvertFrom-Json
$files = $tree.tree | Where-Object {
    $_.type -eq "blob" `
        -and $_.path -notmatch "^(pdf|comsol_models)/" `
        -and $_.path -notmatch "(^|/)__pycache__/" `
        -and $_.path -notmatch "(^|/)\.DS_Store$" `
        -and $_.path -notmatch "\.pyc$"
}

foreach ($file in $files) {
    $dest = Join-Path $targetRoot $file.path
    if ((Test-Path -LiteralPath $dest) -and ((Get-Item -LiteralPath $dest).Length -eq $file.size)) {
        continue
    }

    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
    $blobUrl = "https://api.github.com/repos/wjc9011/COMSOL_Multiphysics_MCP/git/blobs/$($file.sha)"
    $blob = curl.exe -L -A "Mozilla/5.0" -H "Accept: application/vnd.github+json" $blobUrl | ConvertFrom-Json

    if ($blob.encoding -ne "base64") {
        throw "Unsupported blob encoding for $($file.path): $($blob.encoding)"
    }

    $bytes = [Convert]::FromBase64String(($blob.content -replace "\s", ""))
    [IO.File]::WriteAllBytes($dest, $bytes)
    Write-Host "downloaded $($file.path)"
}

foreach ($dir in @("knowledge_base", "comsol_models", "pdf")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $targetRoot $dir) | Out-Null
}

Write-Host "Minimal COMSOL MCP source is ready at $targetRoot"
