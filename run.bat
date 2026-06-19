@echo off
cd /d "%~dp0"
echo --- Smart Attendance Full-Stack Start: %DATE% %TIME% --- > run_debug.log

echo Starting Python Flask Backend... >> run_debug.log
if exist ".venv\Scripts\python.exe" (
    start "Smart Attendance Backend" /min .venv\Scripts\python.exe app.py
    echo Flask Backend launched via virtual environment. >> run_debug.log
) else (
    start "Smart Attendance Backend" /min python app.py
    echo Flask Backend launched via global python. >> run_debug.log
)

echo Starting React Frontend... >> run_debug.log
cd frontend
if exist "node_modules" (
    echo Launching Vite development server... >> run_debug.log
    
    :: Wait 2 seconds for the backend to start up
    timeout /t 2 /nobreak >nul
    
    :: Automatically open default web browser to the frontend url
    start http://localhost:5173
    
    :: Run the dev server in the foreground
    npm run dev
) else (
    echo node_modules not found. Please run npm install in the frontend directory. >> run_debug.log
    echo node_modules not found in frontend directory.
    pause
)
