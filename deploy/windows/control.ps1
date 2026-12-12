#requires -Version 5.1
<#
Start, stop, restart, or inspect the two per-user Scheduled Tasks.
Run from the project root:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\control.ps1 -Action Status
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("Start", "Stop", "Restart", "Status")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
$Tasks = @(
    "AI Software Factory API",
    "AI Software Factory Worker"
)

foreach ($Name in $Tasks) {
    $Task = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
    if (-not $Task) {
        Write-Host "NOT INSTALLED: $Name" -ForegroundColor Yellow
        continue
    }

    switch ($Action) {
        "Start" {
            Start-ScheduledTask -TaskName $Name
            Write-Host "START REQUESTED: $Name" -ForegroundColor Green
        }
        "Stop" {
            Stop-ScheduledTask -TaskName $Name
            Write-Host "STOP REQUESTED: $Name" -ForegroundColor Yellow
        }
        "Restart" {
            Stop-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
            Start-ScheduledTask -TaskName $Name
            Write-Host "RESTART REQUESTED: $Name" -ForegroundColor Green
        }
        "Status" {
            $Current = Get-ScheduledTask -TaskName $Name
            $Info = Get-ScheduledTaskInfo -TaskName $Name
            [pscustomobject]@{
                Task = $Name
                State = [string]$Current.State
                LastRunTime = $Info.LastRunTime
                LastTaskResult = $Info.LastTaskResult
            }
        }
    }
}
