# Automated script to create GitHub repository and push code
# This script will attempt to create the repo and push automatically

$repoName = "analysis-of-diaphragm-wall-using-plaxis-2d-opensees-py"
$username = "hridaycd"
$description = "Analysis of diaphragm wall using Plaxis 2D/OpenSees.Py - M.Tech Project"

Write-Host "=== Automated GitHub Repository Setup ===" -ForegroundColor Cyan
Write-Host ""

# Check for GitHub token in environment or git config
$token = $env:GITHUB_TOKEN
if (-not $token) {
    # Try to get from git credential store (unlikely but worth trying)
    $token = git config --global github.token 2>$null
}

if ($token) {
    Write-Host "GitHub token found. Creating repository..." -ForegroundColor Green
    
    $headers = @{
        "Authorization" = "token $token"
        "Accept" = "application/vnd.github.v3+json"
    }
    
    $body = @{
        name = $repoName
        description = $description
        private = $false
        auto_init = $false
    } | ConvertTo-Json
    
    try {
        $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $headers -Body $body -ContentType "application/json" -ErrorAction Stop
        
        Write-Host "Repository created successfully!" -ForegroundColor Green
        Write-Host "  URL: $($response.html_url)" -ForegroundColor Cyan
        Write-Host ""
        
        # Ensure remote is set
        git remote remove origin 2>$null
        git remote add origin $response.clone_url 2>$null
        
        Write-Host "Pushing code to GitHub..." -ForegroundColor Cyan
        git push -u origin main
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "Successfully pushed to GitHub!" -ForegroundColor Green
            Write-Host "  Repository: $($response.html_url)" -ForegroundColor Cyan
        } else {
            Write-Host "Push failed. Check your credentials." -ForegroundColor Red
        }
    }
    catch {
        Write-Host "Error creating repository: $($_.Exception.Message)" -ForegroundColor Red
        if ($_.Exception.Response.StatusCode -eq 401) {
            Write-Host "Token is invalid or expired." -ForegroundColor Yellow
        }
        Write-Host ""
        Write-Host "Falling back to manual push..." -ForegroundColor Yellow
        git push -u origin main
    }
}
else {
    Write-Host "No GitHub token found." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Attempting to push anyway (repository must exist on GitHub)..." -ForegroundColor Cyan
    Write-Host ""
    
    # Ensure remote is set correctly
    git remote remove origin 2>$null
    git remote add origin "https://github.com/$username/$repoName.git"
    
    # Try to push - this will prompt for credentials if needed
    Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
    Write-Host "If prompted, use your GitHub username and a Personal Access Token as password." -ForegroundColor Yellow
    Write-Host ""
    
    git push -u origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "Successfully pushed to GitHub!" -ForegroundColor Green
        Write-Host "  Repository: https://github.com/$username/$repoName" -ForegroundColor Cyan
    }
    else {
        Write-Host ""
        Write-Host "Push failed. Possible reasons:" -ForegroundColor Red
        Write-Host "1. Repository does not exist. Create it at: https://github.com/new" -ForegroundColor Yellow
        Write-Host "   Name: $repoName" -ForegroundColor White
        Write-Host "   DO NOT initialize with README, .gitignore, or license" -ForegroundColor Red
        Write-Host ""
        Write-Host "2. Authentication failed. You need:" -ForegroundColor Yellow
        Write-Host "   - GitHub username: $username" -ForegroundColor White
        Write-Host "   - Personal Access Token (not password)" -ForegroundColor White
        Write-Host "   Get token at: https://github.com/settings/tokens" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "After creating the repository, run this script again." -ForegroundColor Green
    }
}
