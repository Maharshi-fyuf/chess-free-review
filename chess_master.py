import chess
import chess.engine
import requests
import os
import matplotlib.pyplot as plt
from requests.exceptions import RequestException

# 1. SECURE CONFIGURATION 
# Hardcode the path or use a verified directory to prevent OS Injection
ENGINE_PATH = os.path.join("stockfish_engine", "stockfish", "stockfish-windows-x86-64-avx2.exe")

def get_master_data(fen):
    """Fetches Grandmaster statistics with robust error handling """
    url = f"https://explorer.lichess.ovh/master?fen={fen}"
    try:
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            return response.json()
    except RequestException: # Prevent crash on network failure 
        return None
    return None

def get_eval_bar(score):
    clamped = max(-5, min(5, score))
    pos = int((clamped + 5) * 2) 
    return "[" + "=" * pos + "|" + "-" * (20 - pos) + "]"

def save_eval_graph(eval_history):
    if not eval_history: return
    try:
        plt.figure(figsize=(10, 5))
        plt.plot(eval_history, marker='o', linestyle='-', color='blue')
        plt.axhline(0, color='black', linewidth=1)
        plt.title("Game Evaluation Flow")
        plt.ylabel("White Advantage")
        plt.grid(True)
        plt.savefig("game_eval_flow.png")
        print("\n>> Session Graph saved: 'game_eval_flow.png'")
    except Exception as e:
        print(f"\n>> Graph Error: {e}")

def run_master_analysis():
    if not os.path.exists(ENGINE_PATH):
        print(f"Error: Engine not found at {ENGINE_PATH}")
        return

    # 2. CONTEXT MANAGER 
    # Use 'with' to ensure the process is killed even if the script crashes
    try:
        with chess.engine.SimpleEngine.popen_uci(ENGINE_PATH) as engine:
            board = chess.Board()
            eval_history = [0.3] # Starting position eval
            
            print("--- Hardened Chess Intelligence Terminal ---")
            print("Commands: [Move (e4)], [FEN], [undo], [quit]\n")
            
            while not board.is_game_over():
                print(f"\n{board}")
                user_input = input(f"\nMove/FEN/Undo/Quit: ").strip()

                if user_input.lower() == 'quit': break
                if user_input.lower() == 'undo':
                    if board.move_stack:
                        board.pop()
                        if len(eval_history) > 1: eval_history.pop()
                    continue

                # Input Handling
                if "/" in user_input:
                    try: board = chess.Board(user_input)
                    except: 
                        print(">> Invalid FEN")
                        continue
                else:
                    try: board.push_san(user_input)
                    except: 
                        print(">> Invalid Move")
                        continue

                # 3. ACCURATE BLUNDER DETECTION 
                try:
                    analysis = engine.analyse(board, chess.engine.Limit(time=0.4), multipv=3)
                    if not analysis: continue
                    
                    score_obj = analysis[0]["score"].white()
                    curr_score = score_obj.score(mate_score=10000) / 100
                    
                    # Compare current score against the previous position's eval
                    prev_score = eval_history[-1]
                    # If board.turn is BLACK, it means White just moved.
                    # A drop in eval (prev - curr) > 2.0 is a White blunder.
                    diff = prev_score - curr_score if board.turn == chess.BLACK else curr_score - prev_score
                    blunder_tag = " [!!! BLUNDER !!!]" if diff > 2.0 else "" 

                    eval_history.append(curr_score)

                    # Output
                    print(f"\nEval: {curr_score:+.2f} {get_eval_bar(curr_score)}{blunder_tag}")
                    
                    # Master DB Lookup
                    db = get_master_data(board.fen())
                    if db and db.get('moves'):
                        print(f"GM Games: {db['white'] + db['draws'] + db['black']}")

                    for i, info in enumerate(analysis):
                        pv = [m.uci() for m in info["pv"][:5]]
                        print(f" Choice {i+1}: {' -> '.join(pv)}")
                except Exception as e:
                    print(f"Analysis error: {e}")

    except Exception as e:
        print(f"Engine initialization error: {e}")
    finally:
        save_eval_graph(eval_history)

if __name__ == "__main__":
    run_master_analysis()