Write-Host "Restarting Liquor Supply Chain containers..." -ForegroundColor Cyan

Set-Location -Path $PSScriptRoot

docker-compose restart

Write-Host "`nContainers restarted successfully!" -ForegroundColor Green
