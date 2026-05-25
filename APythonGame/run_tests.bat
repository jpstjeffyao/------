@echo off
echo =======================================================
echo Neon Breaker - Running Automated Tests
echo =======================================================
python -m pytest tests/ -v
echo.
pause
