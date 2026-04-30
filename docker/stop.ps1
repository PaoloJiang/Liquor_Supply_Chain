Write-Host "Stopping Liquor Supply Chain containers..." -ForegroundColor Yellow

Set-Location -Path $PSScriptRoot

docker-compose down

Write-Host "`nContainers stopped successfully!" -ForegroundColor Green
Write-Host "To remove all data volumes, run: docker-compose down -v" -ForegroundColor Yellow
