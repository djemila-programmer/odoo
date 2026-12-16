@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Serveur Odoo
cd /d "%~dp0.."
if not exist "config\saf_env.bat" call "%~dp0\00_detecter_environnement.bat" silent
call config\saf_env.bat
if not exist "config\saf_odoo.conf" (
  echo Configuration absente : lancez d'abord scripts\01_installer.bat
  pause & exit /b 1
)
echo ============================================================
echo  SAF MANAGEMENT - Demarrage d'Odoo
echo  Adresse : http://localhost:%ODOO_PORT%
echo  Fermez cette fenetre ou Ctrl+C pour arreter le serveur.
echo ============================================================
start "" /min cmd /c "timeout /t 8 >nul & start http://localhost:%ODOO_PORT%"
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management
pause
