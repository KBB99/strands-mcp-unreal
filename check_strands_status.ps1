# Strands Agent System Status Check Script
# This script checks the status of all Strands services

$ErrorActionPreference = 'Stop'

Write-Host "========================================"
Write-Host "Strands Agent System Status" -ForegroundColor Cyan
Write-Host "========================================"
Write-Host ""

$services = @(
    @{Name="MCP Server"; URL="http://localhost:8000/"; Port=8000},
    @{Name="HTTP Agent Server"; URL="http://localhost:8002/"; Port=8002},
    @{Name="HTTPS Agent Server"; URL="https://localhost:8443/"; Port=8443}
)

foreach ($service in $services) {
    Write-Host ("Checking {0} on port {1}..." -f $service.Name, $service.Port) -ForegroundColor Yellow

    # Check if port is listening
    $pattern = (":{0} " -f $service.Port)
    $portCheck = netstat -ano | Select-String $pattern | Select-String "LISTENING"

    if ($portCheck) {
        $procId = ($portCheck.ToString() -split '\s+')[-1]
        Write-Host ("  OK: Port {0} is listening (PID: {1})" -f $service.Port, $procId) -ForegroundColor Green

        # Try to make HTTP request (best-effort)
        try {
            $isHttps = ($service.URL -like "https:*")
            if ($isHttps) {
                $response = Invoke-WebRequest -Uri $service.URL -TimeoutSec 5 -SkipCertificateCheck
            } else {
                $response = Invoke-WebRequest -Uri $service.URL -TimeoutSec 5
            }

            if ($null -ne $response.StatusCode) {
                Write-Host ("  OK: Service responded (HTTP {0})" -f $response.StatusCode) -ForegroundColor Green
            } else {
                Write-Host "  NOTE: Service responded (no HTTP status code available)" -ForegroundColor Yellow
            }

            # Try to parse JSON response for extra details
            try {
                $json = $response.Content | ConvertFrom-Json
                if ($null -ne $json -and $json.PSObject.Properties.Name -contains 'service') {
                    Write-Host ("  Service: {0}" -f $json.service) -ForegroundColor Green
                }
                if ($null -ne $json -and $json.PSObject.Properties.Name -contains 'agent_status') {
                    $as = $json.agent_status
                    if ($null -ne $as -and $as.PSObject.Properties.Name -contains 'total_commands_processed') {
                        Write-Host ("  Commands processed: {0}" -f $as.total_commands_processed) -ForegroundColor Green
                    }
                }
            } catch {
                Write-Host "  NOTE: Response is not JSON (or JSON parsing failed)" -ForegroundColor Yellow
            }
        } catch {
            Write-Host ("  WARN: Port is listening but service not responding: {0}" -f $_.Exception.Message) -ForegroundColor Yellow
        }
    } else {
        Write-Host ("  FAIL: Port {0} is not listening" -f $service.Port) -ForegroundColor Red
    }

    Write-Host ""
}

# Check external API
Write-Host "Checking external API..." -ForegroundColor Yellow
try {
    $resp = Invoke-WebRequest -Uri "https://api.thedimessquare.com/" -TimeoutSec 10
    if ($null -ne $resp.StatusCode) {
        Write-Host ("  OK: https://api.thedimessquare.com/ responded (HTTP {0})" -f $resp.StatusCode) -ForegroundColor Green
    } else {
        Write-Host "  NOTE: api.thedimessquare.com responded (no HTTP status code available)" -ForegroundColor Yellow
    }
} catch {
    Write-Host ("  WARN: External API not responding: {0}" -f $_.Exception.Message) -ForegroundColor Yellow
    Write-Host "    (This may be normal if DNS/ALB is still propagating)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "CloudFront Frontend: https://d1u690gz6k82jo.cloudfront.net/" -ForegroundColor Magenta
Write-Host ""

# Show recent log entries if available
if (Test-Path "strands_processes.json") {
    try {
        $processInfo = Get-Content "strands_processes.json" | ConvertFrom-Json
        if ($processInfo -and $processInfo.StartTime) {
            Write-Host ("System started at: {0}" -f $processInfo.StartTime) -ForegroundColor Cyan
        }
    } catch {
        Write-Host "Could not read strands_processes.json" -ForegroundColor Yellow
    }
}