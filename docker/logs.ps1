Set-Location -Path $PSScriptRoot

param(
    [string]$Service = "",
    [int]$Lines = 50
)

if ($Service) {
    Write-Host "Showing logs for service: $Service" -ForegroundColor Cyan
    docker-compose logs -f --tail $Lines $Service
} else {
    Write-Host "Showing all logs" -ForegroundColor Cyan
    docker-compose logs -f --tail $Lines
}
