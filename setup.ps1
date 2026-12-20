$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$root = $PSScriptRoot
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Write-Utf8([string]$Path, [string]$Content) {
    [System.IO.File]::WriteAllText($Path, $Content, $utf8)
}
function Check-LastExit([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)." }
}
$backend = Join-Path $root 'backend'
$python = Join-Path $backend '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    & python -m venv (Join-Path $backend '.venv')
    Check-LastExit 'Virtual environment creation'
}
& $python -m pip install -r (Join-Path $backend 'requirements.txt')
Check-LastExit 'Python dependency installation'
$envPath = Join-Path $backend '.env'
if (Test-Path $envPath) {
    $content = [System.IO.File]::ReadAllText($envPath)
} else {
    $content = [System.IO.File]::ReadAllText((Join-Path $backend '.env.example'))
}
$match = [regex]::Match($content, '(?m)^SUPPORTFLOW_TOKEN\s*=\s*([a-fA-F0-9]{64})\s*$')
if ($match.Success) {
    $token = $match.Groups[1].Value
} else {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $token = -join ($bytes | ForEach-Object { $_.ToString('x2') })
    $content = [regex]::Replace($content, '(?m)^\s*SUPPORTFLOW_TOKEN\s*=.*(?:\r?\n|$)', '')
    $content = $content.TrimEnd() + "`r`nSUPPORTFLOW_TOKEN=$token`r`n"
}
# Deliberately retain only the safe sandbox configuration for delivery.
$content = [regex]::Replace($content, '(?m)^\s*SANDBOX_MODE\s*=.*(?:\r?\n|$)', '')
$content = $content.TrimEnd() + "`r`nSANDBOX_MODE=true`r`n"
Write-Utf8 $envPath $content
$frontEnv = Join-Path $root 'frontend\.env.local'
Write-Utf8 $frontEnv "BACKEND_URL=http://127.0.0.1:8001`r`nSUPPORTFLOW_TOKEN=$token`r`n"
Push-Location $backend
try {
    & $python -c "from app.main import app; print('Database and API initialized')"
    Check-LastExit 'Database initialization'
} finally { Pop-Location }
Push-Location (Join-Path $root 'frontend')
try {
    & npm.cmd ci
    Check-LastExit 'Frontend dependency installation'
} finally { Pop-Location }
Write-Host 'Setup complete. Run start-backend.ps1 and start-frontend.ps1 in separate terminals.'
