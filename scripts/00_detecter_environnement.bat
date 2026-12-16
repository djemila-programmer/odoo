@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Détection de l'environnement
cd /d "%~dp0.."
echo ============================================================
echo  SAF MANAGEMENT - Detection de l'environnement Odoo
echo  (lecture seule : rien n'est modifie dans votre Odoo)
echo ============================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0detecter_environnement.ps1"
if errorlevel 1 (
  echo.
  echo La detection a echoue. Voir docs\GUIDE_INSTALLATION.md ^(chemins manuels^).
  if /I not "%~1"=="silent" pause
  exit /b 1
)
echo.
echo Rapport enregistre dans config\rapport_environnement.txt
if /I not "%~1"=="silent" pause
