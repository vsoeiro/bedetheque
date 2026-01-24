# GitHub Workflow Trigger - Windows Service

This service automatically triggers the `worker.yml` workflow in the Bedetheque repository every 15 minutes.

## Prerequisites

1. **GitHub Personal Access Token (PAT)** with `Actions: Read and write` permission
2. **PowerShell 5.1+** (included in Windows 10/11)
3. **Administrator permissions** to install the service

## Quick Installation

1. **Open PowerShell as Administrator**

2. **Run the installer:**
   ```powershell
   cd "e:\Users\Victor-Soeiro\Data\bedetheque\services"
   .\install_service.ps1
   ```

3. **Choose option 1** (Full installation)

4. **Paste your GitHub Token** when prompted

5. **Done!** The service will start automatically.

## Useful Commands

### Manage via PowerShell

```powershell
# Check status
Get-Service GitHubWorkflowTrigger

# Stop
Stop-Service GitHubWorkflowTrigger

# Start
Start-Service GitHubWorkflowTrigger

# View logs
Get-Content .\trigger.log -Tail 50
```

### Manage via Menu

```powershell
.\install_service.ps1
```

## Test Manually

```powershell
# Run once (no loop)
.\trigger_workflow.ps1 -Once
```

## Files

| File | Description |
|------|-------------|
| `trigger_workflow.ps1` | Main script that makes the POST request |
| `install_service.ps1` | Service installer |
| `.github_token` | GitHub token (created during installation) |
| `trigger.log` | Execution logs |
| `nssm.exe` | NSSM (downloaded automatically) |

## Troubleshooting

### "Token not found"
- Set the `GITHUB_TOKEN` environment variable, or
- Run `.\install_service.ps1` and choose option 2 to configure the token

### "Error 404"
- Verify that the `worker.yml` workflow exists in the repository
- Verify that the token has access to the repository

### "Error 403"
- The token doesn't have `Actions` permission
- Generate a new token with the correct permissions
