@echo off
REM Startup script for Funding Rate Arbitrage Bot
REM Sets UTF-8 encoding for proper emoji display

chcp 65001 > nul
echo.
echo ============================================================
echo    FUNDING RATE ARBITRAGE BOT - STARTING
echo ============================================================
echo.

venv\Scripts\python.exe src/main.py

pause
