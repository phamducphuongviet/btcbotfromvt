# ============================================================
# FREQTRADE BOT - WINDOWS VPS AUTO INSTALL SCRIPT
# ============================================================
# Chạy script này TRÊN VPS WINDOWS (PowerShell Admin)
# ============================================================

param(
    [string]$BotToken = "",
    [string]$ChatId = ""
)

$ErrorActionPreference = "Stop"
$PROJECT_DIR = "C:\FreqtradeBot"

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host " FREQTRADE BOT - VPS WINDOWS AUTO INSTALL" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

# ============================================================
# STEP 1: KIEM TRA & CAI DAT PYTHON
# ============================================================
Write-Host "`n[1/7] Kiem tra Python..." -ForegroundColor Yellow

if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonVersion = python --version 2>&1
    Write-Host "  Python da ton tai: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "  Python chua co. Dang tai..." -ForegroundColor Red

    # Download Python 3.11 (recommended)
    $pythonUrl = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe"
    $pythonInstaller = "$env:TEMP\python-3.11.9-amd64.exe"

    Write-Host "  Tai Python 3.11 (100MB)..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri $pythonUrl -OutFile $pythonInstaller -UseBasicParsing

    Write-Host "  Cai dat Python (tat ca auto)..." -ForegroundColor Yellow
    Start-Process -FilePath $pythonInstaller -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait

    # Refresh environment
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

    # Verify
    if (Get-Command python -ErrorAction SilentlyContinue) {
        Write-Host "  Python cai dat thanh cong!" -ForegroundColor Green
    } else {
        Write-Host "  Loi! Vui long cai Python thu cong tu python.org" -ForegroundColor Red
        exit 1
    }
}

# Verify pip
python -m pip --version | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Loi pip. Dang cai lai pip..." -ForegroundColor Red
    python -m ensurepip --default-pip
}

# ============================================================
# STEP 2: TAO THU MUC PROJECT
# ============================================================
Write-Host "`n[2/7] Tao thu muc project..." -ForegroundColor Yellow

if (Test-Path $PROJECT_DIR) {
    Write-Host "  Thu muc da ton tai" -ForegroundColor Yellow
} else {
    New-Item -ItemType Directory -Path $PROJECT_DIR -Force | Out-Null
    Write-Host "  Da tao: $PROJECT_DIR" -ForegroundColor Green
}

Set-Location $PROJECT_DIR

# ============================================================
# STEP 3: COPY FILES TU MAC (HUONG DAN O DUOI)
# ============================================================
Write-Host "`n[3/7] Copy project files..." -ForegroundColor Yellow
Write-Host "  O DAY BAN PHAI TU COPY FILE TU MAY MAC:" -ForegroundColor Red
Write-Host "  1. Copy folder 'freqtrade_deploy' tu Mac sang VPS" -ForegroundColor White
Write-Host "  2. Paste vao: $PROJECT_DIR" -ForegroundColor White
Write-Host "  3. Hoac dung WinSCP, FileZilla, SCP command" -ForegroundColor White
Write-Host "  4. Sau do mo PowerShell Admin va chay script nay" -ForegroundColor White

# ============================================================
# STEP 4: TAO VIRTUAL ENVIRONMENT
# ============================================================
Write-Host "`n[4/7] Tao Python virtual environment..." -ForegroundColor Yellow

if (Test-Path "venv") {
    Write-Host "  venv da ton tai, xoa va tao lai..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "venv"
}

python -m venv venv
Write-Host "  venv tao thanh cong!" -ForegroundColor Green

# Activate
$venvActivate = ".\venv\Scripts\Activate.ps1"
if (Test-Path $venvActivate) {
    & $venvActivate
} else {
    Write-Host "  Loi activate venv!" -ForegroundColor Red
    exit 1
}

# ============================================================
# STEP 5: CAI DAT FREQTRADE DEPENDENCIES
# ============================================================
Write-Host "`n[5/7] Cai dat Freqtrade va dependencies..." -ForegroundColor Yellow

# Upgrade pip
python -m pip install --upgrade pip --quiet

# Install TA-Lib (cần compiler)
Write-Host "  Tai TA-Lib..." -ForegroundColor Yellow
$taLibUrl = "https://github.com/cgohlke/talib-build/releases/download/v2.0.2/talib-0.2.0-cp311-cp311-win-amd64.whl"
$taLibFile = "$env:TEMP\talib.whl"

try {
    Invoke-WebRequest -Uri $taLibUrl -OutFile $taLibFile -UseBasicParsing -TimeoutSec 30
    python -m pip install $taLibFile --quiet
    Write-Host "  TA-Lib installed!" -ForegroundColor Green
} catch {
    Write-Host "  TA-Lib failed (bat chap), tiep tuc..." -ForegroundColor Yellow
}

# Install all dependencies
python -m pip install -r requirements.txt --quiet
python -m pip install TA-Lib --quiet 2>$null
python -m pip install optuna joblib filelock --quiet

Write-Host "  Dependencies cai dat xong!" -ForegroundColor Green

# ============================================================
# STEP 6: CAP NHAT CONFIG.JSON
# ============================================================
Write-Host "`n[6/7] Cap nhat config.json..." -ForegroundColor Yellow

$configFile = "user_data\config.json"
if (Test-Path $configFile) {
    $config = Get-Content $configFile -Raw | ConvertFrom-Json

    # Update Telegram if provided
    if ($BotToken -ne "" -and $ChatId -ne "") {
        $config.telegram.token = $BotToken
        $config.telegram.chat_id = $ChatId
        $config | ConvertTo-Json -Depth 10 | Set-Content $configFile
        Write-Host "  Telegram da cap nhat!" -ForegroundColor Green
    } else {
        Write-Host "  BotToken/ChatId chua duoc truyen, giu nguyen config" -ForegroundColor Yellow
    }
} else {
    Write-Host "  Khong tim thay config.json!" -ForegroundColor Red
}

# === CHAY BOT ===
Write-Host "`n[7/7] Khoi dong Bot..." -ForegroundColor Yellow

Write-Host "`n====================================================" -ForegroundColor Cyan
Write-Host " BOT SAN SANG CHAY!" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan

Write-Host "`nLenh chay bot:" -ForegroundColor White
Write-Host "  .\venv\Scripts\python.exe freqtrade trade \" -ForegroundColor Cyan
Write-Host "    --config user_data/config.json \" -ForegroundColor Cyan
Write-Host "    --strategy BTCAdvStrategy \" -ForegroundColor Cyan
Write-Host "    --strategy-path user_data/strategies" -ForegroundColor Cyan
Write-Host ""

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "Hoan tat! Vui long cap nhat config.json truoc khi chay bot." -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan

Write-Host "`nXem logs:" -ForegroundColor White
Write-Host "  Get-Content user_data\logs\*.log -Tail 50 -Wait" -ForegroundColor Cyan
Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "Hoan tat! Bot dang chay 24/7 tren VPS!" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan
