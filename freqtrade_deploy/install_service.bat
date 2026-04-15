@echo off
chcp 65001 >nul
echo ========================================================
echo   FREQTRADE BOT - INSTALL AS WINDOWS SERVICE
echo ========================================================
echo.

REM ========================================================
REM  STEP 1: CAI DAT NSSM (Non-Sucking Service Manager)
REM  Download: https://nssm.cc/release/nssm-3.5.0.2.zip
REM ============================================================

echo [1/5] Tai NSSM (Non-Sucking Service Manager)...
set NSSM_URL=https://nssm.cc/release/nssm-3.5.0.2.zip
set NSSM_ZIP=%TEMP%\nssm.zip
set NSSM_DIR=%~dp0nssm

if exist "%~dp0nssm\nssm.exe" (
    echo   NSSM da ton tai
) else (
    echo   Dang tai NSSM...
    curl -L -o %NSSM_ZIP% %NSSM_URL% 2>nul
    powershell -Command "Expand-Archive -Path '%NSSM_ZIP%' -DestinationPath '%~dp0' -Force"
    if exist "%~dp0nssm-3.5.0.2\win64\nssm.exe" (
        move "%~dp0nssm-3.5.0.2\win64\nssm.exe" "%~dp0nssm\nssm.exe"
        rmdir /s /q "%~dp0nssm-3.5.0.2"
    )
    echo   NSSM tai xong!
)

echo.
echo [2/5] Kiem tra Python Virtual Environment...
if not exist "%~dp0venv\Scripts\python.exe" (
    echo   ERROR: Khong tim thay venv! Hay chay install.ps1 truoc!
    pause
    exit /b 1
)
echo   OK!

echo.
echo [3/5] Tao thu muc logs...
if not exist "%~dp0user_data\logs" mkdir "%~dp0user_data\logs"
echo   OK!

echo.
echo [4/5] Tao Windows Service voi NSSM...
%~dp0nssm\nssm.exe install FreqtradeBot ^
    "%~dp0venv\Scripts\python.exe" ^
    "freqtrade trade --config %~dp0user_data\config.json --strategy BTCAdvStrategy --strategy-path %~dp0user_data/strategies --state running"
%~dp0nssm\nssm.exe set FreqtradeBot AppDirectory "%~dp0"
%~dp0nssm\nssm.exe set FreqtradeBot AppStdout "%~dp0user_data\logs\service_output.log"
%~dp0nssm\nssm.exe set FreqtradeBot AppStderr "%~dp0user_data\logs\service_error.log"
%~dp0nssm\nssm.exe set FreqtradeBot DisplayName "Freqtrade BTC Bot"
%~dp0nssm\nssm.exe set FreqtradeBot Description "BTC/USDT Trading Bot - Freqtrade 24/7"
%~dp0nssm\nssm.exe set FreqtradeBot Start SERVICE_AUTO_START
%~dp0nssm\nssm.exe set FreqtradeBot AppRestartDelay 10000
%~dp0nssm\nssm.exe set FreqtradeBot AppRestartSeconds 10
echo   OK!

echo.
echo [5/5] Khoi dong service...
net start FreqtradeBot
echo.

echo ========================================================
echo   SERVICE DA DUOC CAI DAT THANH CONG!
echo ========================================================
echo.
echo Lenh quan ly:
echo   net start FreqtradeBot    - Khoi dong bot
echo   net stop FreqtradeBot     - Dung bot
echo   nssm edit FreqtradeBot    - Chinh sua cau hinh
echo   nssm remove FreqtradeBot   - Xoa service
echo.
echo Logs: user_data\logs\service_output.log
echo.
pause