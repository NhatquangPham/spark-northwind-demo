param([switch]$Verify)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$env:PYTHONUTF8 = '1'
$pythonExe = Join-Path $projectRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonExe)) { throw 'Chạy scripts/setup.ps1 trước.' }
if (-not (Test-Path -LiteralPath 'data/raw/Orders.csv')) {
    & $pythonExe scripts/prepare_data.py --mode auto
    if ($LASTEXITCODE -ne 0) { throw 'Chuẩn bị dữ liệu thất bại' }
}
if ($Verify) {
    & $pythonExe -m pytest --basetemp work/pytest-launcher --junitxml evidence/pytest-launcher.xml
    if ($LASTEXITCODE -ne 0) { throw 'Kiểm thử thất bại' }
    & $pythonExe scripts/run_pipeline.py --compare --final-demo
    if ($LASTEXITCODE -ne 0) { throw 'Pipeline thất bại' }
}
& $pythonExe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
