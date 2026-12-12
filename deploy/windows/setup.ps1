#requires -Version 5.1
<#
One-time, per-user Windows setup for AI Software Factory.
Run from repository root:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
No administrator rights or paid services are required.
#>
$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $ProjectRoot

Write-Host "`n=== AI Software Factory - Windows setup ===" -ForegroundColor Cyan
$PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if (-not $PythonLauncher) {
    throw "Khong tim thay Python Launcher. Cai Python 3.11+ tu python.org, chon Add Python to PATH, roi chay lai."
}
& py -3.11 --version
if ($LASTEXITCODE -ne 0) { throw "Can Python 3.11. Cai Python 3.11+ roi chay lai script." }

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[1/5] Tao moi truong Python..." -ForegroundColor Yellow
    & py -3.11 -m venv (Join-Path $ProjectRoot ".venv")
    if ($LASTEXITCODE -ne 0) { throw "Khong tao duoc moi truong Python." }
} else {
    Write-Host "[1/5] Da co moi truong Python." -ForegroundColor Green
}

Write-Host "[2/5] Cai dat ung dung va dependencies..." -ForegroundColor Yellow
& $VenvPython -m pip install --disable-pip-version-check -e .
if ($LASTEXITCODE -ne 0) { throw "Cai dependencies that bai. Kiem tra Internet va chay lai script." }

$EnvPath = Join-Path $ProjectRoot ".env"
$ExampleEnv = Join-Path $ProjectRoot ".env.example"
if (-not (Test-Path $EnvPath) -and (Test-Path $ExampleEnv)) { Copy-Item $ExampleEnv $EnvPath }
if (-not (Test-Path $EnvPath)) { throw "Khong tim thay .env hoac .env.example." }

New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "data") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "logs") | Out-Null

Write-Host "[3/5] Dang ky tu khoi dong khi ban dang nhap Windows..." -ForegroundColor Yellow
$CurrentUser = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$Principal = New-ScheduledTaskPrincipal -UserId $CurrentUser -LogonType Interactive -RunLevel Limited
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$Trigger = New-ScheduledTaskTrigger -AtLogOn -User $CurrentUser
$ApiAction = New-ScheduledTaskAction -Execute $VenvPython -Argument "-m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory $ProjectRoot
$WorkerAction = New-ScheduledTaskAction -Execute $VenvPython -Argument "-m app.supervisor" -WorkingDirectory $ProjectRoot

Register-ScheduledTask -TaskName "AI Software Factory API" -Action $ApiAction -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "Local AI Software Factory API" -Force | Out-Null
Register-ScheduledTask -TaskName "AI Software Factory Worker" -Action $WorkerAction -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "AI Software Factory background worker supervisor" -Force | Out-Null

Write-Host "[4/5] Khoi dong API va worker..." -ForegroundColor Yellow
Start-ScheduledTask -TaskName "AI Software Factory API"
Start-ScheduledTask -TaskName "AI Software Factory Worker"

Write-Host "[5/5] Cho API va worker heartbeat san sang (toi da 30 giay)..." -ForegroundColor Yellow
$ApiReady = $false
$WorkerReady = $false
$HealthWait = [Diagnostics.Stopwatch]::StartNew()
while ($HealthWait.Elapsed.TotalSeconds -lt 30) {
    if (-not $ApiReady) {
        try {
            Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" -TimeoutSec 2 | Out-Null
            $ApiReady = $true
            Write-Host "  API: healthy" -ForegroundColor Green
        } catch {
            # API may still be starting; continue within the bounded wait below.
        }
    }

    if ($ApiReady -and -not $WorkerReady) {
        try {
            $Runtime = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/runtime/status" -TimeoutSec 2
            $OnlineWorkers = @($Runtime.workers | Where-Object { $_.online -eq $true })
            $WorkerReady = $OnlineWorkers.Count -gt 0
            if ($WorkerReady) {
                Write-Host "  Worker heartbeat: healthy ($($OnlineWorkers.Count) online)" -ForegroundColor Green
            }
        } catch {
            # Runtime endpoint or worker heartbeat may not be ready yet.
        }
    }

    if ($ApiReady -and $WorkerReady) { break }
    Start-Sleep -Seconds 1
}
$HealthWait.Stop()

if (-not $ApiReady -or -not $WorkerReady) {
    $ApiTask = Get-ScheduledTask -TaskName "AI Software Factory API" -ErrorAction SilentlyContinue
    $WorkerTask = Get-ScheduledTask -TaskName "AI Software Factory Worker" -ErrorAction SilentlyContinue
    throw "Chua san sang sau 30 giay. API healthy=$ApiReady; Worker heartbeat=$WorkerReady; task API=$($ApiTask.State), Worker=$($WorkerTask.State). Mo Task Scheduler de xem Last Run Result. Khong the xac nhan cai dat thanh cong."
}

Write-Host "`nCai dat va kiem tra API + worker heartbeat thanh cong tren tai khoan Windows hien tai." -ForegroundColor Green
Write-Host "API docs: http://127.0.0.1:8000/docs"
Write-Host "Runtime: http://127.0.0.1:8000/api/v1/runtime/status"
Write-Host "Mo giao dien: Start-Process 'http://127.0.0.1:8000/'"
Write-Host "`nMay phai bat, khong Sleep va co Internet. Tac vu tu chay sau khi tai khoan nay dang nhap."
Write-Host "AI mac dinh la offline fallback; khong bat API tra phi."
