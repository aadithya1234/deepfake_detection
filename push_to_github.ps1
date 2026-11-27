# Pushes the deepfake_detection folder to GitHub with the models split into 95 MB parts in models/
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Fail($msg) { Write-Host "`nSTOPPED: $msg" -ForegroundColor Red; Read-Host "Press Enter to close"; exit 1 }
function Step($msg) { Write-Host "`n=== $msg ===" -ForegroundColor Cyan }

# 0. Find 7-Zip
$sevenZip = @("C:\Program Files\7-Zip\7z.exe", "C:\Program Files (x86)\7-Zip\7z.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $sevenZip) { Fail "7-Zip is not installed. Install it from https://www.7-zip.org and run this script again." }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "git is not installed or not on PATH." }

$h5    = "deepfake_detection\my_model.h5"
$keras = "deepfake_detection\my_model.keras.py"
if (-not (Test-Path $h5) -or -not (Test-Path $keras)) { Fail "Couldn't find $h5 and $keras." }

# 1. Compress + split models into 95 MB parts
Step "1/5 Compressing and splitting the models (takes a few minutes)"
New-Item -ItemType Directory -Force models | Out-Null
Get-ChildItem models -Filter "deepfake_models.7z.*" -ErrorAction SilentlyContinue | Remove-Item -Force
& $sevenZip a -v95m "models\deepfake_models.7z" $h5 $keras
if ($LASTEXITCODE -ne 0) { Fail "7-Zip failed (exit code $LASTEXITCODE). Probably not enough free disk space." }
Get-ChildItem models | Format-Table Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}

# 2. Ignore the original big model files and this script; drop LFS
Step "2/5 Updating .gitignore"
"*.h5`n*.keras`n*.keras.py`npush_to_github.ps1" | Set-Content .gitignore
if (Test-Path .gitattributes) { Remove-Item .gitattributes -Force }

# 3. Fresh history so the old 312 MB commit is never pushed
Step "3/5 Creating a fresh commit (git add can take a few minutes)"
$ErrorActionPreference = "Continue"
git checkout --orphan clean
git rm -r --cached . -q --ignore-unmatch
git add .
git commit -q -m "Deepfake detection: full project, models split in models/"
if ($LASTEXITCODE -ne 0) { Fail "git commit failed. Check the messages above." }
git branch -D main 2>$null
git branch -m main

# 4. Checks
Step "4/5 Checking nothing is over GitHub's 100 MB limit"
$parts = git ls-files models
if (-not $parts) { Fail "No model parts are in the commit." }
Write-Host "Model parts in the commit:"; $parts | ForEach-Object { Write-Host "  $_" }
$tooBig = git ls-files | ForEach-Object { Get-Item -LiteralPath $_ -ErrorAction SilentlyContinue } | Where-Object { $_.Length -gt 100MB }
if ($tooBig) { $tooBig | ForEach-Object { Write-Host "  $($_.FullName)" }; Fail "These files are over 100 MB, so GitHub would reject the push." }
Write-Host "OK: no file over 100 MB." -ForegroundColor Green

# 5. Push
Step "5/5 Pushing to GitHub (a sign-in window may pop up)"
git config http.postBuffer 524288000
git push -u origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nThe push failed." -ForegroundColor Yellow
    Write-Host "- 'Repository not found': create an empty repo called deepfake_detection on github.com, then run this script again."
    Write-Host "- 'rejected': GitHub has an older copy. If nothing on it matters, run:  git push -u origin main --force"
    Read-Host "Press Enter to close"; exit 1
}
Write-Host "`nDONE: pushed to $(git remote get-url origin)" -ForegroundColor Green
Read-Host "Press Enter to close"
