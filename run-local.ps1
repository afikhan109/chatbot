$env:PYTHONUTF8 = "1"
Set-Location -LiteralPath $PSScriptRoot
$logPath = Join-Path $PSScriptRoot "local-app.live.log"
& "C:\Users\afikh\AppData\Local\Python\bin\python.exe" "app.py" *> $logPath
