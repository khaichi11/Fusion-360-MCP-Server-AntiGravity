#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Installs the Fusion 360 MCP plugin for Antigravity on Windows.
.PARAMETER Endpoint
    Streamable HTTP endpoint of your local Autodesk Fusion 360 MCP server.
    Defaults to http://127.0.0.1:27182/mcp.
#>
param(
    [string]$Endpoint = "http://127.0.0.1:27182/mcp"
)

$ErrorActionPreference = "Stop"

$PluginDir = Join-Path $HOME ".gemini\config\plugins\fusion-360"
New-Item -ItemType Directory -Path $PluginDir -Force | Out-Null

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Copy-Item -Path (Join-Path $ScriptRoot "plugin.json") -Destination (Join-Path $PluginDir "plugin.json") -Force
Copy-Item -Path (Join-Path $ScriptRoot "README.md") -Destination (Join-Path $PluginDir "README.md") -Force

$McpConfig = @{
    mcpServers = @{
        "fusion-360" = @{
            url = $Endpoint
        }
    }
} | ConvertTo-Json -Depth 4

Set-Content -Path (Join-Path $PluginDir "mcp_config.json") -Value $McpConfig -Encoding UTF8

Write-Host ""
Write-Host "[OK] Installed Fusion 360 MCP plugin to:" -ForegroundColor Green
Write-Host "     $PluginDir"
Write-Host "     Endpoint: $Endpoint"
Write-Host ""

# Optional connectivity check
Write-Host "Checking Fusion 360 MCP server connectivity..." -ForegroundColor Cyan
try {
    $initBody = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"installer-check","version":"1.0.0"}}}'
    $resp = Invoke-RestMethod -Uri $Endpoint -Method Post -ContentType "application/json" -Headers @{ Accept = "application/json, text/event-stream" } -Body $initBody -TimeoutSec 3
    $serverName = $resp.result.serverInfo.name
    $serverVer = $resp.result.serverInfo.version
    Write-Host "[OK] Connected to $serverName v$serverVer at $Endpoint" -ForegroundColor Green
} catch {
    Write-Host "[!] Could not reach $Endpoint right now." -ForegroundColor Yellow
    Write-Host "    Make sure Autodesk Fusion 360 is open with the MCP Server enabled, then refresh MCP Servers in Antigravity."
}

Write-Host ""
Write-Host "Next step: Open Antigravity -> Additional Options (...) -> MCP Servers (or start a new chat)." -ForegroundColor Cyan
