"""Analyze the main line of a completed PGN game using Stockfish."""

import argparse
from pathlib import Path

import chess
import chess.engine
import chess.pgn

from engine_config import find_stockfish


def analyze_pgn(file_path):
    with open(file_path, encoding="utf-8-sig") as pgn:
        game = chess.pgn.read_game(pgn)
    if game is None or game.errors:
        raise ValueError("The PGN does not contain a valid first game.")

    print(f"Analyzing: {game.headers.get('White')} vs {game.headers.get('Black')}")
    board = game.board()
    with chess.engine.SimpleEngine.popen_uci(find_stockfish()) as engine:
        limit = chess.engine.Limit(time=0.1)
        previous = engine.analyse(board, limit)["score"].white().score(mate_score=10000) / 100
        for move in game.mainline_moves():
            number, side, move_name = board.fullmove_number, board.turn, board.san(move)
            board.push(move)
            score = engine.analyse(board, limit)["score"].white().score(mate_score=10000) / 100
            loss = previous - score if side == chess.WHITE else score - previous
            blunder = " [BLUNDER]" if loss > 2.0 else ""
            print(f"{number}{'.' if side == chess.WHITE else '...'} {move_name} | Eval: {score:+.2f}{blunder}")
            previous = score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", nargs="?", type=Path, default=Path(__file__).resolve().with_name("game.pgn"))
    args = parser.parse_args()
    try:
        analyze_pgn(args.pgn)
    except (OSError, ValueError, chess.engine.EngineError) as exc:
        parser.exit(1, f"Analysis failed: {exc}\n")
