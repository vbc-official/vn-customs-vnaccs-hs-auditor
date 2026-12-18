<#
.SYNOPSIS
    Chay doi soat chung tu hai quan VNACCS/VCIS va kiem tra hop le C/O cho lo hang nhap khau.
.DESCRIPTION
    Wrapper PowerShell goi customs_doc_reconciler.py (Python 3.12) va co_validity_checker.js (Node.js)
    de kiem tra toan dien ho so nhap khau truoc khi truyen to khai VNACCS.
.PARAMETER InputPath
    Duong dan toi file JSON mo ta ho so lo hang. Mac dinh su dung templates/sample-import-shipment.json.
.PARAMETER AsJson
    Xuat ket qua dang JSON.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$InputPath,

    [switch]$AsJson
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($InputPath)) {
    $InputPath = Join-Path $RepoRoot 'templates\sample-import-shipment.json'
}

if (-not (Test-Path -LiteralPath $InputPath)) {
    throw "Khong tim thay file ho so: $InputPath"
}

$PythonExe = 'C:\Users\DELL\AppData\Local\Programs\Python\Python312\python.exe'
if (-not (Test-Path -LiteralPath $PythonExe)) {
    $PythonExe = 'python'
}

$ReconcilerScript = Join-Path $PSScriptRoot 'customs_doc_reconciler.py'
$CoCheckerScript = Join-Path $PSScriptRoot 'co_validity_checker.js'

if ($AsJson) {
    & $PythonExe $ReconcilerScript --input $InputPath --json
    & node $CoCheckerScript $InputPath --json
} else {
    Write-Host '==> [1/2] Doi soat chung tu VNACCS/VCIS...' -ForegroundColor Cyan
    & $PythonExe $ReconcilerScript --input $InputPath

    Write-Host ''
    Write-Host '==> [2/2] Kiem tra hop le C/O...' -ForegroundColor Cyan
    & node $CoCheckerScript $InputPath
}
