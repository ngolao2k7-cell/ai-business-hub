@echo off
setlocal
cd /d "%~dp0"
title AI Software Factory
if not exist ".venv\Scripts\python.exe" (
  echo Chua cai dat AI Software Factory. Dang chay bo cai dat...
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0deploy\windows\setup.ps1"
  if errorlevel 1 (
    echo Cai dat that bai. Hay chup man hinh loi gui lai.
    pause
    exit /b 1
  )
)
echo Dang kiem tra dich vu...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$u='http://127.0.0.1:8000/api/v1/health'; try { Invoke-RestMethod $u -TimeoutSec 2 | Out-Null } catch { try { Start-ScheduledTask -TaskName 'AI Software Factory API' -ErrorAction Stop; Start-ScheduledTask -TaskName 'AI Software Factory Worker' -ErrorAction SilentlyContinue } catch { & '%~dp0.venv\Scripts\python.exe' -m pip install -e '%~dp0'; if ($LASTEXITCODE -ne 0) { exit 1 }; & powershell -NoProfile -ExecutionPolicy Bypass -File '%~dp0deploy\windows\setup.ps1'; if ($LASTEXITCODE -ne 0) { exit 1 }; Start-ScheduledTask -TaskName 'AI Software Factory API'; Start-ScheduledTask -TaskName 'AI Software Factory Worker' }; for($i=0;$i -lt 20;$i++){ Start-Sleep -Seconds 1; try { Invoke-RestMethod $u -TimeoutSec 2 | Out-Null; break } catch {} } }; try { Invoke-RestMethod $u -TimeoutSec 2 | Out-Null; Start-Process 'http://127.0.0.1:8000/' } catch { Write-Host 'API chua san sang. Kiem tra Task Scheduler.' -ForegroundColor Red; exit 1 }"
if errorlevel 1 pause
endlocal
