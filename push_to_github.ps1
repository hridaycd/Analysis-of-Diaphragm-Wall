# Simple script to push to GitHub
# Usage: .\push_to_github.ps1

$repoName = "analysis-of-diaphragm-wall-using-plaxis-2d-opensees-py"
$username = "hridaycd"

Write-Host "Adding remote and pushing to GitHub..." -ForegroundColor Cyan

# Remove existing remote if any
git remote remove origin 2>$null

# Add remote
git remote add origin "https://github.com/$username/$repoName.git"

Write-Host ""
Write-Host "Remote added: https://github.com/$username/$repoName.git" -ForegroundColor Green
Write-Host ""
Write-Host "Now pushing to GitHub..." -ForegroundColor Cyan
Write-Host "You may be prompted for credentials." -ForegroundColor Yellow
Write-Host "If prompted for password, use a GitHub Personal Access Token." -ForegroundColor Yellow
Write-Host ""

# Push
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host "Repository: https://github.com/$username/$repoName" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "Push failed. Make sure:" -ForegroundColor Red
    Write-Host "1. Repository exists at: https://github.com/$username/$repoName" -ForegroundColor Yellow
    Write-Host "2. You have a GitHub Personal Access Token" -ForegroundColor Yellow
    Write-Host "3. Use the token as your password when prompted" -ForegroundColor Yellow
}

