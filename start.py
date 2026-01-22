import subprocess
import sys
import time

def start_services():
    print("🚀 KávéSpot rendszer indítása...")

    # Backend indítása (FastAPI)
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"]
    )

    # Várunk egy kicsit, hogy a backend elinduljon
    time.sleep(2)

    # Frontend indítása (Streamlit)
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "frontend/app.py"]
    )

    try:
        # Folyamatban tartjuk a scriptet
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\nLeállítás...")
        backend_process.terminate()
        frontend_process.terminate()

if __name__ == "__main__":
    start_services()