@echo off
setlocal
cd /d "%~dp0"
if not defined LAB_PHP set "LAB_PHP=C:\xampp\php\php.exe"
if not exist "%LAB_PHP%" set "LAB_PHP=php"
"%LAB_PHP%" tools\setup.php
if errorlevel 1 goto error
echo Open http://localhost/PHPLab04/ after starting Apache and MySQL.
pause
exit /b 0
:error
echo Check MySQL, config/config.php and the PHP installation.
pause
exit /b 1
