$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot 'backend')
try {
    & .\.venv\Scripts\python.exe -m compileall app tests -q
    if ($LASTEXITCODE -ne 0) { throw 'Python compilation failed' }
    & .\.venv\Scripts\python.exe -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw 'Backend tests failed' }
    & .\.venv\Scripts\python.exe evaluate.py --output ../docs/evaluation-fixture.json
    if ($LASTEXITCODE -ne 0) { throw 'Fixture evaluation failed' }
} finally { Pop-Location }
Push-Location (Join-Path $PSScriptRoot 'frontend')
try {
    & npm.cmd run typecheck
    if ($LASTEXITCODE -ne 0) { throw 'TypeScript check failed' }
    & npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'Next.js build failed' }
} finally { Pop-Location }
