@echo off
rem Regenerate the figures and videos used in the documents.
rem The files are written to source\images and source\_static\videos.
rem Usage:
rem   make_figures.bat              regenerate everything
rem   make_figures.bat ch08 ch10    regenerate only the given chapters
rem   make_figures.bat --no-video   skip the videos (faster)
setlocal
cd /d "%~dp0examples"

python make_figures.py %*
if errorlevel 1 (
    echo.
    echo Failed to make the figures.
    endlocal
    exit /b 1
)

echo.
echo The figures were written to source\images and source\_static\videos.
endlocal
