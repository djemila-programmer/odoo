@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Installation
cd /d "%~dp0.."
echo ============================================================
echo  SAF MANAGEMENT - Installation du module (base : saf_management)
echo  Aucune base existante n'est supprimee ni ecrasee.
echo ============================================================
call "%~dp0\00_detecter_environnement.bat" silent >nul 2>&1
if not exist "config\saf_env.bat" (
  echo ERREUR : environnement non detecte. Lancez scripts\00_detecter_environnement.bat
  pause & exit /b 1
)
call config\saf_env.bat
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0generer_config.ps1"
if errorlevel 1 ( echo ERREUR generation config & pause & exit /b 1 )

echo.
echo Version Odoo detectee : %ODOO_VERSION%
echo Configuration SAF     : %CD%\config\saf_odoo.conf
echo.
set /p DEMO="Installer avec les DONNEES DE DEMONSTRATION fictives ([DEMO]) ? (O/N) : "
set "DEMOFLAG="
if /I "%DEMO%"=="O" set "DEMOFLAG=--with-demo"

REM -i installe ; si la base existe deja, Odoo ajoute simplement le module (aucune suppression).
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management -i saf_management %DEMOFLAG% --stop-after-init
if errorlevel 1 (
  echo.
  echo ERREUR pendant l'installation. Consultez les messages ci-dessus.
  pause & exit /b 1
)
echo.
echo Installation terminee. Lancez scripts\02_lancer_saf.bat
pause
