#requires -Version 5.1
<#
Install AI Software Factory API and worker supervisor as Windows Scheduled Tasks.
Run PowerShell as Administrator from the repository root.
#>
$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Python virtual environment not found. Create .venv and install project dependencies first."
}
if (-not (Test-Path (Join-Path $ProjectRoot ".env"))) {
    Write-Warning ".env not found. Configure secrets before enabling external AI providers."
}

$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$Trigger = New-ScheduledTaskTrigger -AtStartup

$ApiAction = New-ScheduledTaskAction -Execute $Python -Argument "-m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory $ProjectRoot
$WorkerAction = New-ScheduledTaskAction -Execute $Python -Argument "-m app.supervisor" -WorkingDirectory $ProjectRoot

Register-ScheduledTask -TaskName "AI Software Factory API" -Action $ApiAction -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "AI Software Factory local API" -Force | Out-Null
Register-ScheduledTask -TaskName "AI Software Factory Worker" -Action $WorkerAction -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "AI Software Factory background worker supervisor" -Force | Out-Null

Start-ScheduledTask -TaskName "AI Software Factory API"
Start-ScheduledTask -TaskName "AI Software Factory Worker"
Write-Host "Installed and started. API: http://127.0.0.1:8000/docs"
Write-Host "Runtime status: http://127.0.0.1:8000/api/v1/runtime/status"
Write-Warning "SYSTEM runs tasks as LocalSystem. Restrict repository and .env permissions; do not expose the API publicly without HTTPS and authentication."
