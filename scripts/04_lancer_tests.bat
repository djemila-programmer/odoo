@echo off
chcp 65001 >nul
title SAF MANAGEMENT - Tests automatises
cd /d "%~dp0.."
call config\saf_env.bat
set "TEST_LOG=%TEMP%\saf_management_test.log"
echo Les tests utilisent une base dediee saf_management_test (creee si absente, jamais supprimee).
echo Installation des applications Odoo requises et de SAF si necessaire...
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management_test -i base,web,mail,sale_management,purchase,stock,account,saf_management --stop-after-init --logfile "%TEST_LOG%"
if errorlevel 1 ( echo ERREUR pendant l'installation de la base de test. & pause & exit /b 1 )
echo Mise a jour de SAF et execution des tests...
"%ODOO_PYTHON%" "%ODOO_BIN%" -c "config\saf_odoo.conf" -d saf_management_test -u saf_management --test-enable --test-tags /saf_management --stop-after-init --log-level=test --logfile "%TEST_LOG%"
if errorlevel 1 ( echo ERREUR pendant les tests SAF. & pause & exit /b 1 )
findstr /C:"0 failed, 0 error(s)" "%TEST_LOG%"
if errorlevel 1 ( echo ERREUR : consultez le journal %TEST_LOG% pour le resultat des tests. & pause & exit /b 1 )
pause
