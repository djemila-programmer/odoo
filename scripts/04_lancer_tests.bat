@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Tests automatises
cd /d "%~dp0.."
call config\saf_env.bat
echo Les tests utilisent une base dediee saf_management_test (creee si absente, jamais supprimee).
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management_test -i saf_management --test-tags /saf_management --stop-after-init --log-level=test
pause
