#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Runs the multi-agent control system test suite
.DESCRIPTION
    This script starts the MCP server and runs test scenarios for multi-agent control
.PARAMETER Scenario
    Test scenario to run (1, 2, or 3). Omit to run all scenarios.
.PARAMETER McpPort
    Port for MCP server (default: 8000)
.PARAMETER SkipServerStart
    Skip starting the MCP server (if already running)
.EXAMPLE
    .\run_multi_agent_test.ps1 -Scenario 1
    .\run_multi_agent_test.ps1 -SkipServerStart
#>

param(
    [int]$Scenario,
    [int]$McpPort = 8000,
    [switch]$SkipServerStart,
    [switch]$Help
)

if ($Help) {
    Get-Help $MyInvocation.MyCommand.Definition -Full
    exit 0
}

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = (Get-Item $ScriptDir).Parent.Parent.FullName
$PythonExe = Join-Path $ProjectRoot "MyProject\Intermediate\PipInstall\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Error "Python not found at: $PythonExe"
    exit 1
}

Write-Host "Multi-Agent Control System Test" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Function to check if port is in use
function Test-Port {
    param($Port)
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $tcp.Connect("127.0.0.1", $Port)
        $tcp.Close()
        return $true
    } catch {
        return $false
    }
}

# Start MCP server if needed
$mcpProcess = $null
if (-not $SkipServerStart) {
    if (Test-Port $McpPort) {
        Write-Host "MCP server already running on port $McpPort" -ForegroundColor Yellow
    } else {
        Write-Host "Starting MCP server on port $McpPort..." -ForegroundColor Green
        $mcpScript = Join-Path $ScriptDir "server.py"
        $mcpProcess = Start-Process -FilePath $PythonExe -ArgumentList $mcpScript -PassThru -NoNewWindow
        Start-Sleep -Seconds 2
        
        if (Test-Port $McpPort) {
            Write-Host "MCP server started successfully" -ForegroundColor Green
        } else {
            Write-Error "Failed to start MCP server"
            exit 1
        }
    }
}

Write-Host ""
Write-Host "IMPORTANT: Ensure Unreal Engine is running with:" -ForegroundColor Yellow
Write-Host "1. StrandsInputServer plugin enabled" -ForegroundColor White
Write-Host "2. Multiple player controllers spawned" -ForegroundColor White
Write-Host "   (Use console command: 'DebugCreatePlayer 1' for second player)" -ForegroundColor White
Write-Host ""

# Prepare test arguments
$testScript = Join-Path $ScriptDir "test_multi_agent.py"
$testArgs = @($testScript, "--mcp-url", "http://localhost:$McpPort")

if ($Scenario) {
    Write-Host "Running test scenario $Scenario..." -ForegroundColor Green
    $testArgs += "--scenario", $Scenario
} else {
    Write-Host "Running all test scenarios..." -ForegroundColor Green
    $testArgs += "--all"
}

# Run tests
try {
    & $PythonExe $testArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Test failed with exit code $LASTEXITCODE"
    }
    Write-Host ""
    Write-Host "Tests completed successfully!" -ForegroundColor Green
} catch {
    Write-Error "Test execution failed: $_"
} finally {
    # Cleanup
    if ($mcpProcess -and -not $mcpProcess.HasExited) {
        Write-Host "Stopping MCP server..." -ForegroundColor Yellow
        Stop-Process -Id $mcpProcess.Id -Force
    }
}

Write-Host ""
Write-Host "Multi-agent test session complete" -ForegroundColor Cyan