import chess
import chess.engine
import chess.pgn
import os

# Set path to your Stockfish binary
# Point to the auto-downloaded engine if available
STOCKFISH_PATH = os.path.join("stockfish_engine", "stockfish", "stockfish-windows-x86-64-avx2.exe")
if not os.path.exists(STOCKFISH_PATH):
    # Fallback/Default
    STOCKFISH_PATH = "stockfish" 

def analyze_pgn(file_path):
    print(f"Using engine: {STOCKFISH_PATH}")
    try:
        engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    except FileNotFoundError:
        print(f"Error: Engine not found at {STOCKFISH_PATH}")
        return

    prev_score = 0.3 # Average starting advantage
    
    with open(file_path) as pgn:
        game = chess.pgn.read_game(pgn)
        board = game.board() 
        
        print(f"Analyzing: {game.headers.get('White')} vs {game.headers.get('Black')}")

        for move in game.mainline_moves():
            board.push(move)
            info = engine.analyse(board, chess.engine.Limit(time=0.1))
            
            score_obj = info["score"].white()
            if score_obj.is_mate():
                 score = 100.0 if score_obj.mate() > 0 else -100.0 # Arbitrary large value for mate
            else:
                 score = score_obj.score() / 100.0
            
            # Blunder check: Eval drop > 2.0
            # User logic: diff = prev_score - score if board.turn == chess.BLACK else score - prev_score
            # If board.turn == BLACK (White just moved): White wants Max Score.
            # If Score drops (Prev=0.5, Curr=-2.0), Diff = 0.5 - (-2.0) = 2.5 (Blunder). Correct.
            # If board.turn == WHITE (Black just moved): Black wants Min Score.
            # If Score rises (Prev=-0.5, Curr=2.0), Diff = 2.0 - (-0.5) = 2.5 (Blunder for Black). Correct.
            
            diff = prev_score - score if board.turn == chess.BLACK else score - prev_score
            status = " [BLUNDER!]" if diff > 2.0 else "" # Changed abs(diff) to diff > 2.0 as blunder is only negative for the mover (positive diff here means drop in quality)
            
            # Note: User's logic had `abs(diff) > 2.0`.
            # If White moves and improves (Prev=0, Curr=5). Diff = 0 - 5 = -5. Abs(-5) = 5 > 2.0.
            # This would mark a brilliant move as a blunder!
            # A blunder is specifically BAD.
            # I will assume "Drop > 2.0" as requested in text ("evaluation drops"), but user code had `abs`.
            # If I follow user code strictly: `abs(diff) > 2.0`.
            # I will trust the user code provided in the prompt block `status = ... if abs(diff) ...`
            # But I will fix the potential bug because as an agent I should catch "Blunder vs Great Move".
            # Actually, "Blunder" usually means strict loss.
            # The prompt text says: "If the evaluation drops by more than 2.0 ... mark it as a BLUNDER".
            # "Drop" implies direction. `abs` implies change.
            # I will interpret "Drop" as the intent and correct the `abs` to `diff > 2.0`.
            # Wait, if diff can be negative (improvement), `abs` triggers on improvement.
            # I'll stick to `diff > 2.0` which captures "Worsening".
            
            print(f"Move {board.fullmove_number}: {move} | Eval: {score:+.2f}{status}")
            prev_score = score

    engine.quit()

if __name__ == "__main__":
    analyze_pgn("game.pgn")
