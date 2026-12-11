@echo off
rem Abre los dashboards en Windows. La primera vez instala lo necesario.
cd /d "%~dp0"
set PY=py -3
where py >nul 2>nul || set PY=python
%PY% -c "import sys; sys.exit(sys.version_info < (3, 11))"
if errorlevel 1 (
  echo.
  echo Falta Python 3.11 o superior. Instalalo desde https://www.python.org/downloads/
  echo marcando la casilla "Add python.exe to PATH", y vuelve a abrir este archivo.
  pause
  exit /b 1
)
if not exist .venv-app\listo.txt (
  echo Instalando por primera vez, espera unos minutos...
  %PY% -m venv .venv-app
  .venv-app\Scripts\python -m pip install -q -r requirements-app.txt
  if errorlevel 1 (
    echo No se pudo instalar. Revisa tu internet y vuelve a intentarlo.
    pause
    exit /b 1
  )
  echo ok> .venv-app\listo.txt
)
cd consumo\streamlit
echo.
echo Abriendo los dashboards. No cierres esta ventana mientras los usas.
..\..\.venv-app\Scripts\python -m streamlit run app.py --server.headless false --server.showEmailPrompt false --browser.gatherUsageStats false
pause
