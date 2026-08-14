$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
  throw '未找到 Python 3。请安装 Python 3.10 或更高版本后重试。'
}
& $python.Source app.py --serve
