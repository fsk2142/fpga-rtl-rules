: <<'WINDOWS'
@echo off
rem cmd.exe ignores the preceding label. The POSIX shell skips this here-document.
setlocal
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "launcher=python"
call :probe
if not errorlevel 1 goto run
set "launcher=python3"
call :probe
if not errorlevel 1 goto run
set "launcher=py -3"
call :probe
if not errorlevel 1 goto run
echo {}
exit /b 0

:probe
call %launcher% -I -c "import sys; raise SystemExit(sys.version_info < (3, 10))" <nul >nul 2>&1
exit /b %errorlevel%

:run
%launcher% -B "%~dp0post_edit_rtl_hook.py" "%~1"
exit /b %errorlevel%
WINDOWS

# Keep environment probes detached from the hook's JSON input and output.
for launcher in python3 python; do
    if command -v "$launcher" >/dev/null 2>&1 &&
        "$launcher" -I -c 'import sys; raise SystemExit(sys.version_info < (3, 10))' </dev/null >/dev/null 2>&1; then
        exec "$launcher" -B "${0%/*}/post_edit_rtl_hook.py" "$@"
    fi
done
printf '%s\n' '{}'
