@echo off
REM Abra o Chrome ASSIM na proxima vez que for entrar na fila.
REM Depois disso, rode: py futebolcard_comprar.py (sem fechar o Chrome).

set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" set "CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"

start "" "%CHROME%" --remote-debugging-port=9222 --user-data-dir="%LOCALAPPDATA%\Google\Chrome\User Data" --profile-directory="Default" "https://brasil.futebolcard.com/"
