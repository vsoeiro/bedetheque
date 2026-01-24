# Windows Service Installer for GitHub Workflow Trigger
# Requires Administrator privileges

#Requires -RunAsAdministrator

$ErrorActionPreference = "Stop"

$ServiceName = "GitHubWorkflowTrigger"
$ServiceDisplayName = "GitHub Workflow Trigger - Bedetheque"
$ServiceDescription = "Triggers the worker.yml workflow in the Bedetheque repository every 15 minutes"
$ScriptPath = "$PSScriptRoot\trigger_workflow.ps1"
$NssmPath = "$PSScriptRoot\nssm.exe"
$NssmUrl = "https://nssm.cc/release/nssm-2.24.zip"
$NssmZip = "$PSScriptRoot\nssm.zip"

function Install-NSSM {
    if (Test-Path $NssmPath) {
        Write-Host "NSSM is already installed." -ForegroundColor Green
        return
    }
    
    Write-Host "Downloading NSSM..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri $NssmUrl -OutFile $NssmZip
    
    Write-Host "Extracting NSSM..." -ForegroundColor Yellow
    Expand-Archive -Path $NssmZip -DestinationPath "$PSScriptRoot\nssm-temp" -Force
    
    # Copy correct executable (64-bit)
    Copy-Item "$PSScriptRoot\nssm-temp\nssm-2.24\win64\nssm.exe" $NssmPath
    
    # Cleanup temp files
    Remove-Item $NssmZip -Force
    Remove-Item "$PSScriptRoot\nssm-temp" -Recurse -Force
    
    Write-Host "NSSM installed successfully!" -ForegroundColor Green
}

function Install-Service {
    # Check if service already exists
    $existingService = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
    if ($existingService) {
        Write-Host "Service already exists. Removing..." -ForegroundColor Yellow
        & $NssmPath stop $ServiceName 2>$null
        & $NssmPath remove $ServiceName confirm
    }
    
    Write-Host "Installing service..." -ForegroundColor Yellow
    
    # Install service using NSSM
    & $NssmPath install $ServiceName "powershell.exe" "-ExecutionPolicy Bypass -NoProfile -File `"$ScriptPath`""
    
    # Configure service
    & $NssmPath set $ServiceName DisplayName $ServiceDisplayName
    & $NssmPath set $ServiceName Description $ServiceDescription
    & $NssmPath set $ServiceName Start SERVICE_AUTO_START
    & $NssmPath set $ServiceName AppStdout "$PSScriptRoot\service_stdout.log"
    & $NssmPath set $ServiceName AppStderr "$PSScriptRoot\service_stderr.log"
    & $NssmPath set $ServiceName AppRotateFiles 1
    & $NssmPath set $ServiceName AppRotateBytes 1048576  # 1MB
    
    Write-Host "Service installed successfully!" -ForegroundColor Green
}

function Set-GitHubToken {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  GITHUB TOKEN CONFIGURATION" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    
    $tokenFile = "$PSScriptRoot\.github_token"
    
    if (Test-Path $tokenFile) {
        Write-Host "Token already configured at: $tokenFile" -ForegroundColor Green
        $overwrite = Read-Host "Do you want to overwrite? (y/n)"
        if ($overwrite -ne "y") {
            return
        }
    }
    
    $token = Read-Host "Paste your GitHub Personal Access Token"
    
    if ([string]::IsNullOrWhiteSpace($token)) {
        Write-Host "Invalid token!" -ForegroundColor Red
        return
    }
    
    # Save token to file
    $token | Out-File -FilePath $tokenFile -NoNewline -Encoding utf8
    
    # Protect file (only admin can read) using SID to avoid locale issues
    try {
        $acl = Get-Acl $tokenFile
        $acl.SetAccessRuleProtection($true, $false)
        
        # Use Well-Known SID for Administrators group (S-1-5-32-544)
        $adminSid = New-Object System.Security.Principal.SecurityIdentifier([System.Security.Principal.WellKnownSidType]::BuiltinAdministratorsSid, $null)
        $adminRule = New-Object System.Security.AccessControl.FileSystemAccessRule($adminSid, "FullControl", "Allow")
        
        $acl.SetAccessRule($adminRule)
        Set-Acl -Path $tokenFile -AclObject $acl
        Write-Host "Token saved securely!" -ForegroundColor Green
    }
    catch {
        Write-Host "Warning: Could not set exclusive permissions for Administrator context. Ensure file is secure." -ForegroundColor Yellow
        Write-Host $_.Exception.Message -ForegroundColor DarkGray
    }
}

function Start-WorkflowService {
    Write-Host "Starting service..." -ForegroundColor Yellow
    Start-Service -Name $ServiceName
    Write-Host "Service started!" -ForegroundColor Green
    
    # Show status
    Get-Service -Name $ServiceName | Format-Table Name, Status, DisplayName -AutoSize
}

function Show-Menu {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  GITHUB WORKFLOW TRIGGER - INSTALLER" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Full Installation (NSSM + Service + Token)"
    Write-Host "2. Configure Token Only"
    Write-Host "3. Start Service"
    Write-Host "4. Stop Service"
    Write-Host "5. Service Status"
    Write-Host "6. Uninstall Service"
    Write-Host "7. Test Trigger (Run Once)"
    Write-Host "0. Exit"
    Write-Host ""
}

# Main menu
while ($true) {
    Show-Menu
    $choice = Read-Host "Choose an option"
    
    switch ($choice) {
        "1" {
            Install-NSSM
            Set-GitHubToken
            Install-Service
            Start-WorkflowService
        }
        "2" {
            Set-GitHubToken
        }
        "3" {
            Start-WorkflowService
        }
        "4" {
            Write-Host "Stopping service..." -ForegroundColor Yellow
            Stop-Service -Name $ServiceName -Force
            Write-Host "Service stopped!" -ForegroundColor Green
        }
        "5" {
            Get-Service -Name $ServiceName | Format-Table Name, Status, DisplayName -AutoSize
        }
        "6" {
            Write-Host "Uninstalling service..." -ForegroundColor Yellow
            & $NssmPath stop $ServiceName 2>$null
            & $NssmPath remove $ServiceName confirm
            Write-Host "Service removed!" -ForegroundColor Green
        }
        "7" {
            Write-Host "Testing trigger..." -ForegroundColor Yellow
            & $ScriptPath -Once
        }
        "0" {
            Write-Host "Exiting..." -ForegroundColor Yellow
            exit
        }
        default {
            Write-Host "Invalid option!" -ForegroundColor Red
        }
    }
    
    Write-Host ""
    Read-Host "Press Enter to continue"
}
