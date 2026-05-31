# Foundry Local NPU Bridge — inditoszkript
# C:\AI\apps\Foundry\start-foundry.ps1

$Python  = 'C:\Users\istva\AppData\Local\Programs\Python\Python312-arm64\python.exe'
$AppPy   = "$PSScriptRoot\app.py"
$LogDir  = 'C:\AI\logs\foundry'
$PassArgs = $args -join ' '

if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$LogFile = $LogDir + '\foundry-' + (Get-Date -Format 'yyyy-MM-dd') + '.log'

function Log($msg) {
    $line = '[' + (Get-Date -Format 'HH:mm:ss') + '] ' + $msg
    Write-Host $line -ForegroundColor Cyan
    Add-Content -Path $LogFile -Value $line -ErrorAction SilentlyContinue
}

# PATH frissites (winget-es foundry)
$env:PATH = [System.Environment]::GetEnvironmentVariable('PATH','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('PATH','User')

# SDK ellenorzes
$sdkCheck = & $Python -c 'import foundry_local_sdk; print("OK")' 2>&1
if ($sdkCheck -notmatch 'OK') {
    Log 'SDK hianyzik — telepites...'
    & $Python -m pip install foundry-local-sdk-winml openai --quiet
    Log 'SDK telepitve.'
} else {
    Log 'SDK OK.'
}

# Foundry service ellenorzes
$svcStatus = (foundry service status 2>&1) -join ' '
if ($svcStatus -notmatch 'Started') {
    Log 'foundry service inditasa (port 5272)...'
    foundry service start
    Start-Sleep -Seconds 3
} else {
    Log 'foundry service mar fut.'
}

Log "app.py inditasa (args: $PassArgs)..."

# Modell env var (default: deepseek-r1-7b, tool calling: qwen2.5-7b)
if (-not $env:FOUNDRY_MODEL) {
    $env:FOUNDRY_MODEL = 'deepseek-r1-7b'
}
$env:FOUNDRY_PORT = '5272'

& $Python $AppPy $PassArgs
