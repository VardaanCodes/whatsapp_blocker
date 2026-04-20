@echo off
echo ==========================================
echo   BUILDING WHACK-A-MOLE FOCUS SYSTEM
echo ==========================================

:: Build the Enforcer (A)
echo Building WHACK (The Enforcer)...
pyinstaller --onefile --noconsole --name "whack" focus_a.py

:: Build the Guard (B)
echo Building MOLE (The Guard)...
pyinstaller --onefile --noconsole --name "mole" focus_b.py

:: Build the Launcher
echo Building LAUNCHER...
pyinstaller --onefile --console focus_launcher.py

echo.
echo ==========================================
echo   BUILD COMPLETE! Check the "dist" folder.
echo ==========================================
pause