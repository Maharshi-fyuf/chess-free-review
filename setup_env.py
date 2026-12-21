"""Check Stockfish and install this repository's Python dependencies."""

from pathlib import Path
import subprocess
import sys

from engine_config import find_stockfish


if __name__ == "__main__":
    try:
        engine = find_stockfish()
    except FileNotFoundError as exc:
        raise SystemExit(str(exc)) from exc
    requirements = Path(__file__).resolve().with_name("requirements.txt")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements)], check=True)
    print(f"Using Stockfish: {engine}")
