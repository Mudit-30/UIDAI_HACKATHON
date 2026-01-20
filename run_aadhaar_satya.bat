@echo off
echo ==================================================
echo      AADHAAR-SATYA INTEGRITY PROTOCOL v2.5
echo ==================================================
echo.

echo [1/4] Initializing Graph Neural Network (GNN)...
".venv\Scripts\python.exe" graph_engine.py

echo [2/4] Generating AI Forecast Models...
".venv\Scripts\python.exe" forecast_engine.py

echo [3/4] Launching Digital Twin Command Center...
".venv\Scripts\python.exe" -m streamlit run app.py --theme.base "dark"

pause
