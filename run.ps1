# Cloud Storage Manager - Startup Script (Windows PowerShell)
# Run this script to start both backend and frontend

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $projectRoot "backend"
$frontendDir = Join-Path $projectRoot "frontend"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "[*] Cloud Storage Manager Startup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[+] Checking Python installation..." -ForegroundColor Green
try {
    $pythonVersion = python --version 2>&1
    Write-Host "    Found: $pythonVersion" -ForegroundColor Yellow
} catch {
    Write-Host "[-] Python not found! Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Setup virtual environment if needed
$venvPath = Join-Path $backendDir ".venv"
if (-not (Test-Path $venvPath)) {
    Write-Host "`n[+] Creating virtual environment..." -ForegroundColor Green
    Set-Location $backendDir
    python -m venv .venv
    Write-Host "    Virtual environment created" -ForegroundColor Yellow
} else {
    Write-Host "`n[+] Virtual environment found" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`n[+] Activating virtual environment..." -ForegroundColor Green
& "$venvPath\Scripts\Activate.ps1"

# Install/update dependencies
Write-Host "`n[+] Installing dependencies..." -ForegroundColor Green
Set-Location $backendDir
pip install -q -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[-] Failed to install dependencies" -ForegroundColor Red
    exit 1
}
Write-Host "    Dependencies installed" -ForegroundColor Yellow

# Check for .env file
Write-Host "`n[+] Checking environment configuration..." -ForegroundColor Green
$envFile = Join-Path $backendDir ".env"
if (-not (Test-Path $envFile)) {
    Write-Host "    [!] .env file not found in backend/" -ForegroundColor Yellow
    Write-Host "    Please add AWS credentials to backend/.env" -ForegroundColor Yellow
} else {
    Write-Host "    .env file found" -ForegroundColor Yellow
}

# Start backend in background
Write-Host "`n[+] Starting Backend (Flask)..." -ForegroundColor Green
Write-Host "    Running on http://localhost:5000" -ForegroundColor Cyan
$backendProcess = Start-Process -FilePath "python" -ArgumentList "app.py" `
                                -WorkingDirectory $backendDir `
                                -NoNewWindow `
                                -PassThru

# Give backend time to start
Start-Sleep -Seconds 2

# Verify backend is running
try {
    $response = Invoke-WebRequest "http://localhost:5000/api/health" -TimeoutSec 2 -ErrorAction Stop
    if ($response.StatusCode -eq 200) {
        Write-Host "    [OK] Backend is running" -ForegroundColor Green
    }
} catch {
    Write-Host "    [!] Could not verify backend... continuing anyway" -ForegroundColor Yellow
}

# Start frontend in background
Write-Host "`n[+] Starting Frontend (Static Server)..." -ForegroundColor Green
Write-Host "    Running on http://localhost:8000" -ForegroundColor Cyan
$frontendProcess = Start-Process -FilePath "python" -ArgumentList "-m", "http.server", "8000" `
                                 -WorkingDirectory $frontendDir `
                                 -NoNewWindow `
                                 -PassThru

# Give frontend time to start
Start-Sleep -Seconds 1

Write-Host "`n================================" -ForegroundColor Cyan
Write-Host "[OK] Application Started Successfully!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "UI Frontend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Backend:  http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Process IDs:" -ForegroundColor Green
Write-Host "  Backend:  $($backendProcess.Id)" -ForegroundColor Yellow
Write-Host "  Frontend: $($frontendProcess.Id)" -ForegroundColor Yellow
Write-Host ""
Write-Host "Tips:" -ForegroundColor Green
Write-Host "  - Open http://localhost:8000 in your browser" -ForegroundColor Yellow
Write-Host "  - To stop: Close both process windows or press Ctrl+C" -ForegroundColor Yellow
Write-Host "  - Logs will appear in the process windows" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to open the application in your browser..." -ForegroundColor Magenta
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Open browser
Start-Process "http://localhost:8000"

Write-Host "`n[OK] Opening application in browser..." -ForegroundColor Green

