@echo off
setlocal
where git >nul 2>nul
if errorlevel 1 (
  echo Git no esta instalado. Instala Git for Windows y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
set /p REPO_URL=Pega la URL HTTPS del repositorio vacio de GitHub: 
if "%REPO_URL%"=="" (
  echo No se proporciono una URL.
  pause
  exit /b 1
)
git remote remove origin 2>nul
git remote add origin "%REPO_URL%"
git branch -M main
git push -u origin main
if errorlevel 1 (
  echo No se pudo publicar. Verifica la URL y la autenticacion de GitHub.
  pause
  exit /b 1
)
echo Repositorio publicado correctamente.
pause
