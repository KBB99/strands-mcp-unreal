# Strands Agent System Startup Script (PowerShell)
# This script starts all necessary services for the shared global agent system

Write-Host "========================================"
Write-Host "Starting Strands Agent System" -ForegroundColor Green
Write-Host "========================================"
Write-Host ""

# Change to the project directory
Set-Location "C:\Users\Administrator\Documents\Unreal Projects"

# Ensure logs directory exists
$logsDir = Join-Path (Get-Location) 'Saved\Logs'
New-Item -ItemType Directory -Path $logsDir -Force | Out-Null

Write-Host "[1/3] Starting MCP Server on port 8000..." -ForegroundColor Yellow
$mcpLog = Join-Path $logsDir 'mcp_server.log'
$mcpErr = Join-Path $logsDir 'mcp_server.err.log'
$mcpProcess = Start-Process -FilePath "MyProject\Intermediate\PipInstall\Scripts\python.exe" `
    -ArgumentList @("-u", "server.py") `
    -WorkingDirectory "CitySample\Tools\StrandsMCP" `
    -PassThru `
    -RedirectStandardOutput $mcpLog `
    -RedirectStandardError $mcpErr
Write-Host "    MCP Server started (PID: $($mcpProcess.Id)) (logs: $mcpLog)" -ForegroundColor Green

# Wait for MCP to initialize
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "[2/3] Starting Shared Agent Server on port 8002..." -ForegroundColor Yellow
$httpLog = Join-Path $logsDir 'shared_agent_http.log'
$httpErr = Join-Path $logsDir 'shared_agent_http.err.log'
$httpProcess = Start-Process -FilePath "MyProject\Intermediate\PipInstall\Scripts\python.exe" `
    -ArgumentList @("-u", "shared_agent_server.py", "--port", "8002") `
    -WorkingDirectory "CitySample\Tools\StrandsMCP" `
    -PassThru `
    -RedirectStandardOutput $httpLog `
    -RedirectStandardError $httpErr
Write-Host "    HTTP Agent Server started (PID: $($httpProcess.Id)) (logs: $httpLog)" -ForegroundColor Green

Write-Host ""
Write-Host "[3/3] Starting HTTPS Shared Agent Server on port 8443..." -ForegroundColor Yellow
$httpsLog = Join-Path $logsDir 'shared_agent_https.log'
$httpsErr = Join-Path $logsDir 'shared_agent_https.err.log'
$httpsProcess = Start-Process -FilePath "MyProject\Intermediate\PipInstall\Scripts\python.exe" `
    -ArgumentList @("-u", "shared_agent_server.py", "--port", "8443", "--ssl") `
    -WorkingDirectory "CitySample\Tools\StrandsMCP" `
    -PassThru `
    -RedirectStandardOutput $httpsLog `
    -RedirectStandardError $httpsErr
Write-Host "    HTTPS Agent Server started (PID: $($httpsProcess.Id)) (logs: $httpsLog)" -ForegroundColor Green

Write-Host ""
Write-Host "========================================"
Write-Host "Startup Complete!" -ForegroundColor Green
Write-Host "========================================"
Write-Host ""
Write-Host "Services running:"
Write-Host "  - MCP Server:          http://localhost:8000/mcp" -ForegroundColor Cyan
Write-Host "  - HTTP Agent Server:   http://localhost:8002" -ForegroundColor Cyan
Write-Host "  - HTTPS Agent Server:  https://localhost:8443" -ForegroundColor Cyan
Write-Host "  - Public API:          https://api.thedimessquare.com" -ForegroundColor Cyan
Write-Host ""
Write-Host "CloudFront Frontend:     https://d1u690gz6k82jo.cloudfront.net/" -ForegroundColor Magenta
Write-Host ""

# Save process IDs for later management
$processInfo = @{
    MCP = $mcpProcess.Id
    HTTP = $httpProcess.Id
    HTTPS = $httpsProcess.Id
    StartTime = Get-Date
}
$processInfo | ConvertTo-Json | Out-File "strands_processes.json" -Encoding UTF8

Write-Host "Process IDs saved to strands_processes.json"
Write-Host ""

# Wait and check services
Write-Host "Checking services..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

$checks = @(
    @{ Name = "MCP Server"; Port = 8000 },
    @{ Name = "HTTP Agent Server"; Port = 8002 },
    @{ Name = "HTTPS Agent Server"; Port = 8443 }
)
foreach ($svc in $checks) {
    $ok = Test-NetConnection -ComputerName '127.0.0.1' -Port $svc.Port -InformationLevel Quiet
    if ($ok) {
        Write-Host ("OK: " + $svc.Name + " is listening on port " + $svc.Port) -ForegroundColor Green
    } else {
        Write-Host ("WARN: " + $svc.Name + " may still be starting (port " + $svc.Port + " not listening yet)") -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "All services have been started!" -ForegroundColor Green