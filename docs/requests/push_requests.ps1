# push_requests.ps1 — push new or changed request files from the local clone to GitHub (main).
# Lives in docs/requests/ of the local clone. Double-click push_requests.bat, or run in PowerShell.
# Safety: it commits ONLY files under docs/requests/. If anything else in the clone has changed,
# it stops without committing, so code and results can never be pushed from this machine by accident.
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $Repo

$branch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -ne "main") { throw "Local clone is on '$branch'. Switch to main first." }

# Every changed or untracked path, relative to the repo root
$changed  = @(git diff --name-only HEAD)
$changed += @(git ls-files --others --exclude-standard)
$changed  = $changed | Where-Object { $_ } | Sort-Object -Unique
$outside  = $changed | Where-Object { -not $_.StartsWith("docs/requests/") }
if ($outside) {
    Write-Host "Changes outside docs/requests/ - nothing was pushed:" -ForegroundColor Red
    $outside | ForEach-Object { Write-Host "  $_" }
    exit 1
}

git fetch origin
git pull --rebase --autostash origin main          # bring in Claude Code's checkpoints first

$changed = @(git diff --name-only HEAD) + @(git ls-files --others --exclude-standard) |
           Where-Object { $_ } | Sort-Object -Unique
if (-not $changed) { Write-Host "Up to date with GitHub; no request changes to push."; exit 0 }

git add -- docs/requests
$files = (git diff --cached --name-only) -join "`n"
git commit -m "requests: update $(Get-Date -Format 'yyyy-MM-dd HH:mm')" -m $files
git push origin main
Write-Host "Pushed $(git rev-parse --short HEAD):" -ForegroundColor Green
Write-Host $files
