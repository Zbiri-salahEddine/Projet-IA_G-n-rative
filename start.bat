@echo off
REM Script de démarrage AISCA v2.0 pour Windows
REM Lance automatiqueement LOCAL + API en parallèle

setlocal enabledelayedexpansion

echo.
echo =======================================================================
echo  AISCA v2.0 - Startup Script (Windows)
echo =======================================================================
echo.

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python n'est pas installé ou non disponible dans PATH
    echo Installez Python 3.9+ depuis https://www.python.org
    pause
    exit /b 1
)

echo [OK] Python détecté
echo.

REM Vérifier les dépendances
echo Vérification des dépendances...
python -c "import fastapi, streamlit, sentence_transformers" >nul 2>&1
if errorlevel 1 (
    echo.
    echo [WARNING] Certaines dépendances sont manquantes!
    echo Exécution: pip install -r requirements.txt
    echo.
    
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Installation des dépendances échouée
        pause
        exit /b 1
    )
)

echo [OK] Dépendances vérifiées
echo.

REM Vérifier le port 8000
netstat -an | findstr :8000 >nul
if not errorlevel 1 (
    echo [WARNING] Port 8000 semble déjà utilisé!
    set /p API_PORT="Entrez un port alternative (ou appuyez sur Entrée pour 8000): "
    if "!API_PORT!"=="" set API_PORT=8000
) else (
    set API_PORT=8000
)

set STREAMLIT_PORT=8501

echo.
echo =======================================================================
echo  DÉMARRAGE DES SERVICES
echo =======================================================================
echo.
echo 📱 Streamlit (LOCAL):  http://localhost:!STREAMLIT_PORT!
echo 🔗 FastAPI (API):      http://localhost:!API_PORT!
echo.
echo Press Ctrl+C pour arrêter tous les services
echo.

REM Lancer dans deux fenêtres PowerShell séparées
start "AISCA - FastAPI" powershell -NoExit -Command "cd '!CD!' ; $env:API_PORT='!API_PORT!' ; python -m uvicorn api:app --host 0.0.0.0 --port !API_PORT!"

timeout /t 2 /nobreak

start "AISCA - Streamlit" powershell -NoExit -Command "cd '!CD!' ; streamlit run app/main.py --server.port !STREAMLIT_PORT!"

echo.
echo Deux fenêtres doivent s'être ouvertes:
echo   1. FastAPI (port !API_PORT!)
echo   2. Streamlit (port !STREAMLIT_PORT!)
echo.
echo Attendez 10-15 secondes pour le démarrage complet...
echo.

timeout /t 15 /nobreak

REM Ouvrir les URLs dans le navigateur
echo.
echo Ouverture des URLs par défaut...
start http://localhost:!API_PORT!/docs
start http://localhost:!STREAMLIT_PORT!

echo.
echo =======================================================================
echo  ✨ AISCA v2.0 est maintenant en cours de démarrage!
echo =======================================================================
echo.
echo Cette fenêtre peut être fermée. Les services continueront à tourner.
echo.

pause
