# Chess Free Review

A local Stockfish-powered prototype for **post-game analysis**, not a full Chess.com Game Review replacement and not for use during live games.

## Quick start

1. Install Python 3.10+.
2. Install Stockfish for your OS and CPU from the [official download page](https://stockfishchess.org/download/), or from your package manager (e.g., `brew install stockfish` on macOS or `sudo apt install stockfish` on Ubuntu/Debian).
3. Choose an executable on your PATH named `stockfish`, or set `STOCKFISH_PATH` to the executable itself. If downloading an archive, extract it first. The path is shared across the Flask app and terminal tools.

   PowerShell, for example:

   ```powershell
   $env:STOCKFISH_PATH = 'C:\tools\stockfish\stockfish-windows-x86-64-avx2.exe'
   ```

   macOS/Linux, if the binary isn't already found:

   ```sh
   export STOCKFISH_PATH="$HOME/tools/stockfish/stockfish"
   ```

4. Create and activate a virtual environment, then run:

   ```sh
   python setup_env.py
   python app.py
   ```

   Open <http://127.0.0.1:5000>. The board loads its JavaScript, CSS and piece graphics from external CDNs, so the web interface needs an internet connection. The PGN CLI below uses the local engine.

## Review a completed game

```sh
python analyze_chess.py game.pgn
```

This prints a white-perspective evaluation after each half-move in the included sample, and flags large drops using a simple threshold. The CLI processes the first game in a PGN file. The browser board is for manual move-by-move analysis and can copy FEN or PGN text; it does not import PGNs or export PNGs. Move labels and accuracy are rough heuristics, not Chess.com's metrics.

## Verify

```sh
python -m unittest discover -s tests
python analyze_chess.py game.pgn
```

The unit tests check executable resolution. The second command checks real Stockfish analysis of the sample; run it after installing the dependencies and engine.
