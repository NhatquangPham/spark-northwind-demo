param([string]$PythonCommand = 'py')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$env:PYTHONUTF8 = '1'
if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
    if ($PythonCommand -eq 'py') { & py -3.11 -m venv .venv } else { & $PythonCommand -m venv .venv }
    if ($LASTEXITCODE -ne 0) { throw 'Cần Python 3.11. Cài từ python.org hoặc truyền -PythonCommand đường dẫn interpreter.' }
}
$pythonExe = Join-Path $projectRoot '.venv/Scripts/python.exe'
& $pythonExe -m ensurepip --upgrade
if ($LASTEXITCODE -ne 0) { throw 'ensurepip thất bại' }
& $pythonExe -m pip install -r requirements-lock.txt
if ($LASTEXITCODE -ne 0) { throw 'Cài dependency thất bại' }
if (-not $env:JAVA_HOME) {
    $javaExe = (Get-Command java -ErrorAction Stop).Source
    $env:JAVA_HOME = Split-Path -Parent (Split-Path -Parent $javaExe)
}
& $pythonExe scripts/build_localfs.py
if ($LASTEXITCODE -ne 0) { throw 'Biên dịch filesystem thất bại. Cần JDK 17 có javac.' }
& $pythonExe scripts/check_env.py
& $pythonExe scripts/smoke_test.py
if ($LASTEXITCODE -ne 0) { throw 'Smoke test Spark thất bại' }
