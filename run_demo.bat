@echo off
chcp 65001 > nul
title LAB 06 - KIEM CHUNG QUORUM GIFFORD
cd /d "%~dp0"
echo ====================================================================
echo   DANG CHAY KIEM CHUNG QUORUM GIFFORD (NR + NW ^> N, NW ^> N/2)
echo ====================================================================
echo.
python run_demo.py
echo.
echo ====================================================================
echo   HOAN TAT. NHAN PHIM BAT KY DE DONG CUA SO.
echo ====================================================================
pause > nul
