$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'frontend')
if (-not (Test-Path 'node_modules') -or -not (Test-Path '.env.local')) {
    throw 'Run setup.ps1 first.'
}
& npm.cmd run dev
exit $LASTEXITCODE
