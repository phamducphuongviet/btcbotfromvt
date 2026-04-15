@echo off
chcp 65001 >nul
title Freqtrade BTC Bot
cd /d %~dp0

echo ========================================================
echo   FREQTRADE BOT - DANG KHOI DONG...
echo ========================================================

REM ========================================================
REM  FREQTRADE BOT AUTOSTART SCRIPT
REM  Cai dat Windows Task Scheduler de chay khi reboot:
REM  schtasks /create /tn "FreqtradeBot" /tr "%~dp0run_bot.bat" /sc onlogon /ru SYSTEM
REM ========================================================

cd /d %~dp0
call venv\Scripts\activate.bat

REM Check if already running
for /f "tokens=2" %%a in ('tasklist /fi "windowtitle eq Freqtrade BTC Bot*" /nh /fo list') do (
    echo Bot dang chay, khong khoi dong lai.
    goto :end
)

REM Run bot with automatic restart on crash
:restart_loop
echo [%date% %time%] Bot khoi dong... >> user_data\logs\restart.log
.\venv\Scripts\python.exe freqtrade trade ^
    --config user_data/config.json ^
    --strategy BTCAdvStrategy ^
    --strategy-path user_data/strategies >> user_data\logs\bot_output.log 2>&1

echo [%date% %time%] Bot bi dung (exit code %errorlevel%) >> user_data\logs\restart.log
echo Dang khoi dong lai sau 10 giay...
timeout /t 10 /nobreak >nul
goto :restart_loop

:end
echo Press any key to exit...
pause >nul
