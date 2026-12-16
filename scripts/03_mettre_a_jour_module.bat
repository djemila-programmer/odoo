@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Mise a jour du module
cd /d "%~dp0.."
call config\saf_env.bat
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management -u saf_management --stop-after-init
pause
