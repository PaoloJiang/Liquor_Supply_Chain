Write-Host "Starting Liquor Supply Chain containers..." -ForegroundColor Green

Set-Location -Path $PSScriptRoot

if (Test-Path ".env.docker") {
    Write-Host "Using .env.docker configuration..." -ForegroundColor Yellow
}

docker-compose up -d --build

Write-Host "`nWaiting for services to be healthy..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

Write-Host "`nContainer status:" -ForegroundColor Green
docker-compose ps

Write-Host "`nApplication URLs:" -ForegroundColor Green
Write-Host "  Frontend: http://localhost" -ForegroundColor White
Write-Host "  Backend API: http://localhost:5000" -ForegroundColor White
Write-Host "  MongoDB: mongodb://localhost:27017" -ForegroundColor White
Write-Host "  Redis: redis://localhost:6379" -ForegroundColor White

Write-Host "`nTo view logs, run: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "To stop services, run: .\stop.ps1" -ForegroundColor Yellow
