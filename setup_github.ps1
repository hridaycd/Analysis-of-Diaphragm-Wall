# PowerShell script to create GitHub repository and push code
# Deep Excavation Analysis Project

$repoName = "analysis-of-diaphragm-wall-using-plaxis-2d-opensees-py"
$username = "hridaycd"
$description = "Analysis of diaphragm wall using Plaxis 2D/OpenSees.Py - M.Tech Project"

Write-Host "Setting up GitHub repository..." -ForegroundColor Cyan
Write-Host ""

# Check for GitHub token
$token = $env:GITHUB_TOKEN
if (-not $token) {
    Write-Host "GitHub token not found in environment variables." -ForegroundColor Yellow
    Write-Host "To create the repository automatically, you need a GitHub Personal Access Token." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Option 1: Create token and set it:" -ForegroundColor Green
    Write-Host "  1. Go to: https://github.com/settings/tokens" -ForegroundColor White
    Write-Host "  2. Generate new token (classic) with 'repo' scope" -ForegroundColor White
    Write-Host "  3. Run: " -NoNewline -ForegroundColor White
    Write-Host '$env:GITHUB_TOKEN="your_token_here"' -ForegroundColor Yellow
    Write-Host "  4. Then run this script again" -ForegroundColor White
    Write-Host ""
    Write-Host "Option 2: Manual setup (continuing...)" -ForegroundColor Green
    Write-Host ""
    
    # Continue with manual setup
    Write-Host "Manual Setup Instructions:" -ForegroundColor Cyan
    Write-Host "1. Create a new repository on GitHub:" -ForegroundColor White
    Write-Host "   https://github.com/new" -ForegroundColor Yellow
    Write-Host "   Repository name: $repoName" -ForegroundColor White
    Write-Host "   Description: $description" -ForegroundColor White
    Write-Host "   Visibility: Your choice (Public/Private)" -ForegroundColor White
    Write-Host "   DO NOT initialize with README, .gitignore, or license" -ForegroundColor Red
    Write-Host ""
    Write-Host "2. After creating, run these commands:" -ForegroundColor White
    Write-Host ""
    
    # Set branch to main
    git branch -M main 2>$null
    
    Write-Host "   git remote add origin https://github.com/$username/$repoName.git" -ForegroundColor Yellow
    Write-Host "   git push -u origin main" -ForegroundColor Yellow
    Write-Host ""
    
    exit 0
}

# Create repository using GitHub API
Write-Host "Creating repository on GitHub..." -ForegroundColor Cyan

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
    $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $headers -Body $body -ContentType "application/json"
    
    Write-Host "Repository created successfully!" -ForegroundColor Green
    Write-Host "   URL: $($response.html_url)" -ForegroundColor Cyan
    Write-Host ""
    
    # Set branch to main
    Write-Host "Setting branch to main..." -ForegroundColor Cyan
    git branch -M main 2>$null
    
    # Add remote
    Write-Host "Adding remote origin..." -ForegroundColor Cyan
    git remote remove origin 2>$null
    git remote add origin $response.clone_url
    
    # Push code
    Write-Host "Pushing code to GitHub..." -ForegroundColor Cyan
    git push -u origin main
    
    Write-Host ""
    Write-Host "Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host "   Repository: $($response.html_url)" -ForegroundColor Cyan
    
} catch {
    Write-Host "Error creating repository: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Falling back to manual setup..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please create the repository manually at: https://github.com/new" -ForegroundColor White
    Write-Host "Then run:" -ForegroundColor White
    Write-Host "  git remote add origin https://github.com/$username/$repoName.git" -ForegroundColor Yellow
    Write-Host "  git branch -M main" -ForegroundColor Yellow
    Write-Host "  git push -u origin main" -ForegroundColor Yellow
}
