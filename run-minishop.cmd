@echo off
setlocal
cd /d "%~dp0"
if not defined LAB_PHP set "LAB_PHP=C:\xampp\php\php.exe"
if not exist "%LAB_PHP%" set "LAB_PHP=php"
echo Open http://localhost:8042/ - MySQL must be running.
"%LAB_PHP%" -S localhost:8042 -t minishop-mvc/public
pause
