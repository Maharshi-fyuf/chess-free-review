import os
import sys
import platform
import zipfile
import requests
import shutil

# CONFIGURATION
ENGINE_DIR = os.path.join("stockfish_engine", "stockfish")
REQUIREMENTS = "requirements.txt"

def setup():
    print("--- Starting Automated Chess Environment Setup ---")

    # 1. Create directory structure
    if not os.path.exists(ENGINE_DIR):
        os.makedirs(ENGINE_DIR)
        print(f">> Created directory: {ENGINE_DIR}")

    # 2. Install dependencies 
    print(">> Installing dependencies from requirements.txt...")
    try:
        os.system(f"{sys.executable} -m pip install -r {REQUIREMENTS}")
    except Exception as e:
        print(f"!! Warning: Dependency install issue: {e}")
        print("!! Proceeding to Engine Setup...")

    # 3. Detect OS and Download Stockfish
    system = platform.system().lower()
    machine = platform.machine().lower()
    
    # URL for Stockfish 16.1 (Latest stable binaries)
    base_url = "https://github.com/official-stockfish/Stockfish/releases/latest/download/"
    
    if "windows" in system:
        download_file = "stockfish-windows-x86-64-avx2.zip"
        binary_name = "stockfish-windows-x86-64-avx2.exe"
    elif "darwin" in system: # macOS
        download_file = "stockfish-macos-x86-64-avx2.tar.gz"
        binary_name = "stockfish-macos-x86-64-avx2"
    else: # Linux
        download_file = "stockfish-ubuntu-x86-64-avx2.tar.gz"
        binary_name = "stockfish-ubuntu-x86-64-avx2"

    target_path = os.path.join(ENGINE_DIR, download_file)
    
    if not os.path.exists(os.path.join(ENGINE_DIR, binary_name)):
        print(f">> Downloading Stockfish for {system}...")
        try:
            response = requests.get(base_url + download_file, stream=True)
            with open(target_path, "wb") as f:
                shutil.copyfileobj(response.raw, f)
            
            # Extracting
            print(">> Extracting engine...")
            if download_file.endswith(".zip"):
                with zipfile.ZipFile(target_path, 'r') as zip_ref:
                    zip_ref.extractall(ENGINE_DIR)
            else:
                import tarfile
                with tarfile.open(target_path, 'r:gz') as tar_ref:
                    tar_ref.extractall(ENGINE_DIR)
            
            os.remove(target_path)
            print(">> Engine setup complete.")
        except Exception as e:
            print(f"!! Download failed: {e}. Please place the binary in {ENGINE_DIR} manually.")
    else:
        print(">> Stockfish engine already present.")

    print("\n--- Setup Finished Successfully ---")

if __name__ == "__main__":
    setup()
