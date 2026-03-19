"""
Script pour lancer AISCA en mode DUAL:
- Streamlit app (local) sur http://localhost:8501
- FastAPI (API REST) sur http://localhost:8000
"""
import os
import subprocess
import sys
import time
from pathlib import Path

def run_dual():
    """Lancer Streamlit et API en parallele"""
    
    print("=" * 60)
    print("[START] AISCA v2.0 - Demarrage MODE DUAL (LOCAL + API)")
    print("=" * 60)
    print()
    
    # Chemins
    root = Path(__file__).resolve().parent
    os.chdir(root)
    
    # Configuration
    api_port = os.getenv("API_PORT", "8000")
    streamlit_port = os.getenv("STREAMLIT_PORT", "8501")
    
    print(f"[PATH] Localisation: {root}")
    print(f"[APP] Streamlit (LOCAL): http://localhost:{streamlit_port}")
    print(f"[API] FastAPI (API): http://localhost:{api_port}")
    print()
    
    processes = []
    
    # ========================
    # 1. Demarrer FastAPI API
    # ========================
    print("[>>>] Demarrage FastAPI API...")
    try:
        cmd_api = [
            sys.executable,
            "-m",
            "uvicorn",
            "api:app",
            "--host", "0.0.0.0",
            "--port", api_port,
        ]
        
        if os.getenv("ENV") == "dev":
            cmd_api.append("--reload")
        
        api_process = subprocess.Popen(
            cmd_api,
            stdout=None,
            stderr=None,
        )
        processes.append(("FastAPI", api_process, f"http://localhost:{api_port}"))
        print(f"   [OK] FastAPI lancee (PID: {api_process.pid})")
    except Exception as e:
        print(f"   [ERROR] Erreur FastAPI: {e}")
        sys.exit(1)
    
    # Attendre que l'API démarre
    time.sleep(2)
    
    # ========================
    # 2. Demarrer Streamlit
    # ========================
    print("[>>>] Demarrage Streamlit (LOCAL)...")
    try:
        cmd_streamlit = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app/main.py",
            "--server.port", streamlit_port,
            "--logger.level=warning",
        ]
        
        streamlit_process = subprocess.Popen(
            cmd_streamlit,
            stdout=None,
            stderr=None,
        )
        processes.append(("Streamlit", streamlit_process, f"http://localhost:{streamlit_port}"))
        print(f"   [OK] Streamlit lancee (PID: {streamlit_process.pid})")
    except Exception as e:
        print(f"   [ERROR] Erreur Streamlit: {e}")
        # Arreter FastAPI
        api_process.terminate()
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("[READY] AISCA v2.0 est maintenant actif!")
    print("=" * 60)
    print()
    print("[ACCESS] Routes:")
    for name, proc, url in processes:
        print(f"   {name:12} -> {url}")
    print()
    print("[OPTIONS] Commandes:")
    print("   - Pour arreter gracieusement: Ctrl+C")
    print("   - Pour redemarrer: reexecutez ce script")
    print()
    
    # Afficher les logs en temps reel
    try:
        while True:
            time.sleep(0.1)
            # Verifier si les processus sont encore actifs
            for name, proc, _ in processes:
                if proc.poll() is not None:
                    print(f"\n[WARN] {name} s'est arrete (code: {proc.returncode})")
    
    except KeyboardInterrupt:
        print("\n\n[STOP] Arret des services...")
        for name, proc, _ in processes:
            print(f"   Arret {name}...", end=" ")
            proc.terminate()
            try:
                proc.wait(timeout=5)
                print("[OK]")
            except subprocess.TimeoutExpired:
                proc.kill()
                print("(force)")
        print("\n[BYE] Au revoir!")
        sys.exit(0)

if __name__ == "__main__":
    run_dual()
