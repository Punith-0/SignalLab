[CmdletBinding()]
param(
    [switch]$Email,
    [ValidateRange(1024, 65535)]
    [int]$Port = 8765
)

$ErrorActionPreference = 'Stop'
$signalRoot = $PSScriptRoot
$signalLocalPython = Join-Path $signalRoot '.venv\Scripts\python.exe'
$signalOriginalPython = 'C:\VS CODE projects\Python\Python Repo\Hih\.venv\Scripts\python.exe'
$signalPython = $null

function Assert-SignalPythonVersion([string]$Executable, [string[]]$Prefix = @()) {
    $signalVersion = & $Executable @Prefix -c 'import sys; print(sys.version.split()[0]); sys.exit(0 if sys.version_info >= (3, 12) else 12)'
    if ($LASTEXITCODE -ne 0) {
        throw "SignalLab requires Python 3.12 or newer to parse the preserved original source. Selected runtime: $Executable ($signalVersion). Install Python 3.12+ and use it to create this app's .venv, then retry."
    }
}

function Test-SignalDependencies([string]$Executable) {
    if (-not (Test-Path -LiteralPath $Executable)) { return $false }
    & $Executable -c 'import flask, numpy, matplotlib' 2>$null
    return ($LASTEXITCODE -eq 0)
}

Push-Location -LiteralPath $signalRoot
try {
    if (Test-Path -LiteralPath $signalLocalPython) {
        $signalPython = $signalLocalPython
    } elseif (Test-SignalDependencies $signalOriginalPython) {
        # Reuse installed dependencies without modifying the original project.
        $signalPython = $signalOriginalPython
    } else {
        Write-Host 'Preparing an isolated Python environment inside SignalLab...'
        if (Test-Path -LiteralPath $signalOriginalPython) {
            Assert-SignalPythonVersion $signalOriginalPython
            & $signalOriginalPython -m venv (Join-Path $signalRoot '.venv')
        } elseif (Get-Command py -ErrorAction SilentlyContinue) {
            Assert-SignalPythonVersion 'py' @('-3')
            & py -3 -m venv (Join-Path $signalRoot '.venv')
        } elseif (Get-Command python -ErrorAction SilentlyContinue) {
            Assert-SignalPythonVersion 'python'
            & python -m venv (Join-Path $signalRoot '.venv')
        } else {
            throw 'Python was not found. Install Python 3.12 or newer, then run start.ps1 again.'
        }
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $signalLocalPython)) {
            throw 'Could not create the local Python environment.'
        }
        $signalPython = $signalLocalPython
    }

    Assert-SignalPythonVersion $signalPython
    if (-not (Test-SignalDependencies $signalPython)) {
        Write-Host 'Installing the app dependencies. This first setup requires internet access.'
        & $signalPython -m pip install -r (Join-Path $signalRoot 'requirements.txt')
        if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check your internet connection and retry.' }
    }

    $signalArguments = @((Join-Path $signalRoot 'server.py'), '--port', "$Port")
    if (-not $Email) {
        $signalArguments += '--demo'
        Write-Host 'LOCAL DEMO ENABLED: choose an on-screen test code, or Email OTP when SMTP is configured.' -ForegroundColor Yellow
        Write-Host 'On-screen demo codes do not send email or verify ownership of an inbox.'
    } else {
        Write-Host 'EMAIL MODE: configure .env with your SMTP relay before signing in.'
    }
    Write-Host "Open http://127.0.0.1:$Port in your browser." -ForegroundColor Cyan
    Write-Host 'Admin: info.punith@gmail.com'
    Write-Host 'Keep this terminal open. Press Ctrl+C to stop the server.'
    & $signalPython @signalArguments
    if ($LASTEXITCODE -ne 0) {
        throw "SignalLab did not start (exit code $LASTEXITCODE). Read the message above. If port $Port is already in use, stop the existing SignalLab window/server first or run: .\start.ps1 -Port 8766"
    }
} finally {
    Pop-Location
}
