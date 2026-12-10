@echo off
setlocal

where wsl.exe >nul 2>nul
if errorlevel 1 (
    echo WSL nao foi encontrado. Instale WSL 2 com a distribuicao Ubuntu.
    exit /b 1
)

pushd "%~dp0.."
wsl.exe --distribution Ubuntu --exec true >nul 2>nul
if errorlevel 1 (
    popd
    echo A distribuicao Ubuntu do WSL nao esta instalada ou nao inicia.
    exit /b 1
)

wsl.exe --distribution Ubuntu --cd "%CD%" --exec bash -lc "./scripts/rodar_demo.sh"
set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
