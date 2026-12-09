@echo off
rem Insert the result of the final test into the presentation kit v3.
rem 1. Fill in RESULT.toml in this folder.  2. Double-click this file (or run it in a terminal).
rem The filled kit appears in ..\with-result\ . The kit without a result is left as it is.
rem If the signed rules differ from the rule proposal, run:  INSERT-RESULT.cmd -AcceptStatedOutcome
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\_tools\make_kit.ps1" -Result %*
echo.
echo The dashboard does not read RESULT.toml. Before the result is shown, check that its screen
echo "Results" gives the same outcome and the same numbers. See RESULT-SLOTS.md, "The dashboard".
echo.
pause
