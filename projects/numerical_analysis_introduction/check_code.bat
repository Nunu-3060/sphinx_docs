@echo off
rem Check the examples and the figure scripts (source/_scripts, source/conf.py)
rem with flake8 and mypy. The settings are in examples/setup.cfg.
setlocal
cd /d "%~dp0"
set RESULT=0

echo [flake8] examples
pushd examples
python -m flake8 .
if errorlevel 1 set RESULT=1
echo [mypy] examples
python -m mypy .
if errorlevel 1 set RESULT=1
popd

echo [flake8] source
python -m flake8 --config examples\setup.cfg source\conf.py source\_scripts
if errorlevel 1 set RESULT=1
echo [mypy] source
python -m mypy --config-file examples\setup.cfg source\conf.py source\_scripts
if errorlevel 1 set RESULT=1

if %RESULT%==0 (echo All checks passed.) else (echo Some checks failed.)
endlocal & exit /b %RESULT%
