@echo off
setlocal
cd /d "%~dp0"
echo Iniciando servidor local para Bitstrips Assets (porta 876)...
echo Abra http://127.0.0.1:876/ no navegador.
echo.
echo (Pressione Ctrl+C para parar)
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 serve.py
) else (
  python serve.py
)
