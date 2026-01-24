# GitHub Workflow Trigger Script
# Triggers the worker.yml workflow via GitHub API
# Runs in a loop every 15 minutes when executed as a service

param(
    [switch]$Once,  # Run only once (for testing)
    [int]$IntervalMinutes = 15
)

$ErrorActionPreference = "Stop"

# Configuration
$Owner = "vsoeiro"
$Repo = "bedetheque"
$WorkflowFile = "worker.yml"
$Branch = "master"
$LogFile = "$PSScriptRoot\trigger.log"

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] $Message"
    Add-Content -Path $LogFile -Value $logMessage
    Write-Host $logMessage
}

function Get-GitHubToken {
    # Try to get token from environment variable
    $token = $env:GITHUB_TOKEN
    
    if (-not $token) {
        # Try to read from .github_token file in script directory
        $tokenFile = "$PSScriptRoot\.github_token"
        if (Test-Path $tokenFile) {
            $token = (Get-Content $tokenFile -Raw).Trim()
        }
    }
    
    if (-not $token) {
        throw "Token not found. Set GITHUB_TOKEN environment variable or create .github_token file."
    }
    
    return $token
}

function Invoke-WorkflowDispatch {
    $token = Get-GitHubToken
    
    $uri = "https://api.github.com/repos/$Owner/$Repo/actions/workflows/$WorkflowFile/dispatches"
    
    $headers = @{
        "Accept" = "application/vnd.github+json"
        "Authorization" = "Bearer $token"
        "X-GitHub-Api-Version" = "2022-11-28"
    }
    
    $body = @{
        "ref" = $Branch
    } | ConvertTo-Json
    
    try {
        $response = Invoke-RestMethod -Uri $uri -Method Post -Headers $headers -Body $body -ContentType "application/json"
        Write-Log "[SUCCESS] Workflow triggered successfully!"
        return $true
    }
    catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        $errorMessage = $_.ErrorDetails.Message
        Write-Log "[ERROR] Failed to trigger workflow: HTTP $statusCode - $errorMessage"
        return $false
    }
}

# Main Execution
Write-Log "=== GitHub Workflow Trigger Started ==="
Write-Log "Repository: $Owner/$Repo"
Write-Log "Workflow: $WorkflowFile"
Write-Log "Interval: $IntervalMinutes minutes"

if ($Once) {
    Write-Log "Mode: Run Once"
    Invoke-WorkflowDispatch
}
else {
    Write-Log "Mode: Service (Continuous Loop)"
    while ($true) {
        Invoke-WorkflowDispatch
        Write-Log "Next run in $IntervalMinutes minutes..."
        Start-Sleep -Seconds ($IntervalMinutes * 60)
    }
}
