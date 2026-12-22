"""Resolve one Stockfish binary used by the web app and terminal scripts."""

import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
LEGACY_WINDOWS = ROOT / "stockfish_engine" / "stockfish" / "stockfish-windows-x86-64-avx2.exe"


def find_stockfish() -> str:
    """Resolve an explicit override, PATH, or a conventional local install."""
    override = os.environ.get("STOCKFISH_PATH", "").strip()
    if override:
        executable = shutil.which(os.path.expanduser(override))
        if executable:
            return executable
        raise FileNotFoundError("STOCKFISH_PATH does not point to an executable Stockfish binary.")

    executable = shutil.which("stockfish")
    if executable:
        return executable

    candidates = (
        (LEGACY_WINDOWS,) if os.name == "nt" else
        (Path("/usr/games/stockfish"), Path("/opt/homebrew/bin/stockfish"), Path("/usr/local/bin/stockfish"))
    )
    for candidate in candidates:
        executable = shutil.which(str(candidate))
        if executable:
            return executable
    raise FileNotFoundError("Stockfish was not found. Install it on PATH or set STOCKFISH_PATH (see README).")
