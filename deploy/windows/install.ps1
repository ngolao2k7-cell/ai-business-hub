#requires -Version 5.1
<#
Compatibility entry point. The supported installer runs as the current user,
not LocalSystem, so it can read the user's .env and project files safely.
#>
$ErrorActionPreference = "Stop"
$SetupScript = Join-Path $PSScriptRoot "setup.ps1"
if (-not (Test-Path $SetupScript)) {
    throw "Missing setup.ps1. Update the repository before installing."
}
& $SetupScript
if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) {
    throw "Windows setup failed."
}
