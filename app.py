from flask import Flask, render_template_string, request, jsonify, send_from_directory
import chess, chess.engine
import math

from engine_config import find_stockfish

app = Flask(__name__)

def calculate_accuracy(diff):
    return round(100 * math.exp(-0.35 * max(0, diff)), 1)

@app.route('/')
def home():
    return render_template_string(HOME_HTML)

@app.route('/analyze_ui')
def analyze_ui():
    return render_template_string(PRO_UI_HTML)

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('fen'), str):
        return jsonify(error="A FEN string is required."), 400
    try:
        board = chess.Board(data['fen'])
        prev_eval = float(data.get('prev_eval', 0.3))
        if not board.is_valid() or not math.isfinite(prev_eval):
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="Invalid chess position or prior evaluation."), 400

    try:
        with chess.engine.SimpleEngine.popen_uci(find_stockfish()) as engine:
            top = engine.analyse(board, chess.engine.Limit(time=0.8))
    except FileNotFoundError:
        return jsonify(error="Stockfish is unavailable. Install it and configure STOCKFISH_PATH (see README)."), 503
    except (OSError, chess.engine.EngineError):
        return jsonify(error="Stockfish could not analyze the position."), 503

    curr_score = top["score"].white().score(mate_score=10000) / 100
    diff = (prev_eval - curr_score) if board.turn == chess.BLACK else (curr_score - prev_eval)
    label = "Blunder" if diff > 2.0 else "Mistake" if diff > 0.8 else "Best"
    move = next(iter(top.get("pv", [])), None)
    return jsonify(
        score=curr_score,
        label=label,
        accuracy=calculate_accuracy(diff),
        best_from=chess.square_name(move.from_square) if move else None,
        best_to=chess.square_name(move.to_square) if move else None,
        opening="Starting Position" if board.fen() == chess.STARTING_FEN else "Custom Position",
    )


HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Pro Chess Review</title>
    <style>
        body { 
            margin: 0; padding: 0; 
            background: url('/static/bg.jpg') no-repeat center center fixed; 
            background-size: cover; 
            font-family: 'Segoe UI', sans-serif; 
            color: #fff;
            display: flex; justify-content: center; align-items: center; height: 100vh;
            backdrop-filter: brightness(0.4);
        }
        .container { text-align: center; background: rgba(0,0,0,0.6); padding: 50px; border-radius: 15px; border: 1px solid rgba(255,255,255,0.1); }
        h1 { font-size: 3em; margin-bottom: 10px; color: #96bc4b; text-shadow: 0 0 10px rgba(150, 188, 75, 0.5); }
        p { font-size: 1.2em; color: #ccc; margin-bottom: 40px; }
        .btn { 
            display: block; width: 300px; padding: 15px; margin: 15px auto; 
            background: linear-gradient(45deg, #96bc4b, #7aa03b); 
            color: white; text-decoration: none; font-size: 1.2em; font-weight: bold; 
            border-radius: 30px; transition: transform 0.2s, box-shadow 0.2s;
        }
        .btn:hover { transform: translateY(-3px); box-shadow: 0 5px 15px rgba(150, 188, 75, 0.4); }
        .btn-secondary { background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); }
        .btn-secondary:hover { background: rgba(255,255,255,0.2); }
    </style>
</head>
<body>
    <div class="container">
        <h1>Pro Chess Review</h1>
        <p>Master your game with professional analysis</p>
        <a href="/analyze_ui" class="btn">Open Analysis Board</a>

    </div>
</body>
</html>
"""

PRO_UI_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Analysis Board</title>
    <link rel="stylesheet" href="https://unpkg.com/@chrisoakman/chessboardjs@1.0.0/dist/chessboard-1.0.0.min.css">
    <script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/chess.js/0.10.3/chess.min.js"></script>
    <script src="https://unpkg.com/@chrisoakman/chessboardjs@1.0.0/dist/chessboard-1.0.0.min.js"></script>
    <style>
        :root { --accent: #96bc4b; --bg: #21201d; --panel: #262421; }
        body { background: var(--bg); color: #fff; font-family: sans-serif; display: flex; justify-content: center; padding: 40px; }
        #layout { display: flex; gap: 30px; max-width: 1100px; width: 100%; }
        #board { width: 500px; border: 5px solid #312e2b; border-radius: 4px; }
        .highlight-best { box-shadow: inset 0 0 3px 3px var(--accent) !important; background-color: rgba(150, 188, 75, 0.4) !important; }
        .highlight-selected { background-color: rgba(255, 255, 255, 0.2) !important; }
        .eval-column { width: 35px; height: 500px; background: #3c3a37; position: relative; border-radius: 4px; overflow: hidden; }
        #eval-fill { width: 100%; height: 50%; background: #fff; position: absolute; bottom: 0; transition: height 0.6s ease; }
        .side-panel { flex: 1; background: var(--panel); padding: 25px; border-radius: 8px; display: flex; flex-direction: column; }
        .acc-text { font-size: 32px; font-weight: bold; color: var(--accent); }
        .move-badge { display: inline-block; padding: 5px 12px; border-radius: 4px; background: #444; margin: 10px 0; font-weight: bold; }
        .controls { display: flex; gap: 10px; margin-top: auto; }
        button { flex: 1; padding: 12px; background: #3c3a37; border: none; color: #fff; border-radius: 4px; cursor: pointer; font-weight: bold; }
        button:hover { background: #4c4a47; }
        .nav-header { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .nav-btn { background: none; border: 1px solid #444; padding: 5px 10px; color: #888; cursor: pointer; }
    </style>
</head>
<body>
    <div id="layout">
        <div class="eval-column"><div id="eval-fill"></div></div>
        <div id="board"></div>
        <div class="side-panel">
            <div class="nav-header">
                <button class="nav-btn" onclick="window.location.href='/'">Home</button>
                <button class="nav-btn" onclick="exportGame()">Copy FEN / PGN</button>
            </div>
            
            <div class="acc-text" id="game-acc">100% Accuracy</div>
            <div id="status-label" class="move-badge">Best Move</div>
            <div id="eval-score" style="font-size: 1.2em; margin-bottom: 10px;">Eval: +0.30</div>
            
            <div style="flex: 1; background: #1c1a17; border-radius: 4px; padding: 10px; overflow-y: auto;">
                <p style="color: #888; font-size: 0.9em;">MOVE HISTORY</p>
                <div id="history-list"></div>
            </div>
            
            <div class="controls">
                <button onclick="undoMove()">Undo</button>
                <button onclick="redoMove()">Redo</button>
            </div>
        </div>
    </div>

    <script>
        var board = null, game = new Chess();
        var redoStack = [], evalHistory = [0.3], totalAcc = 0, moveCount = 0;
        var selectedSquare = null;

        // --- EXPORT FUNCTIONALITY ---
        function exportGame() {
            let pgn = game.pgn();
            let fen = game.fen();
            prompt("Copy FEN or PGN:", `FEN: ${fen}\n\nPGN: ${pgn}`);
        }

        // --- TAP TO MOVE LOGIC ---
        function onSquareClick(square) {
            // If nothing selected, select
            if (!selectedSquare) {
                // Only select if it has a piece of valid color
                var piece = game.get(square);
                if (piece && (piece.color === (game.turn() === 'w' ? 'w' : 'b'))) {
                    selectedSquare = square;
                    highlightSquare(square);
                    return;
                }
            } else {
                // Second click: Try move
                var move = game.move({ from: selectedSquare, to: square, promotion: 'q' });
                
                selectedSquare = null; // Reset selection regardless
                removeSelectionHighlight();

                if (move) {
                    // Valid move
                    board.position(game.fen());
                    redoStack = []; 
                    updateAnalysis();
                } else {
                    // Invalid move, maybe they clicked another piece?
                     var piece = game.get(square);
                     if (piece && (piece.color === (game.turn() === 'w' ? 'w' : 'b'))) {
                         selectedSquare = square; // Switch selection
                         highlightSquare(square);
                     }
                }
            }
        }
        
        function highlightSquare(sq) {
            $('.square-55d63').removeClass('highlight-selected');
            $('.square-' + sq).addClass('highlight-selected');
        }
        
        function removeSelectionHighlight() {
            $('.square-55d63').removeClass('highlight-selected');
        }


        // --- ENGINE LOGIC ---
        function undoMove() {
            const move = game.undo();
            if (move) { redoStack.push(move); evalHistory.pop(); board.position(game.fen()); updateAnalysis(); }
        }

        function redoMove() {
            const move = redoStack.pop();
            if (move) { game.move(move); board.position(game.fen()); updateAnalysis(); }
        }

        function updateAnalysis() {
            $('.square-55d63').removeClass('highlight-best');
            $.ajax({
                url: '/analyze',
                type: 'POST',
                contentType: 'application/json',
                data: JSON.stringify({ fen: game.fen(), prev_eval: evalHistory[evalHistory.length-1] }),
                success: function(data) {
                    if (data.best_from && data.best_to) {
                        $(`.square-${data.best_from}`).addClass('highlight-best');
                        $(`.square-${data.best_to}`).addClass('highlight-best');
                    }
                    if (data.accuracy) { moveCount++; totalAcc += data.accuracy; $('#game-acc').text((totalAcc / moveCount).toFixed(1) + "% Accuracy"); }
                    $('#status-label').text(data.label);
                    $('#eval-score').text("Eval: " + data.score.toFixed(2));
                    $('#eval-fill').css('height', ((data.score + 10) / 20 * 100) + '%');
                    evalHistory.push(data.score);
                    
                    // Update History List (Simple)
                    $('#history-list').html(game.pgn().replace(/\\d+\\./g, '<br><b>$('#history-list').html(game.pgn().replace(/\\d+\\./g, '<br><b>$&</b>')); 
                }</b>'));
                },
                error: function(xhr) {
                    $('#status-label').text(xhr.responseJSON?.error || 'Analysis unavailable');
                }
            });
        }
        
        // --- BOARD INIT ---
        function onDrop(source, target) {
            var move = game.move({ from: source, to: target, promotion: 'q' });
            if (move === null) return 'snapback';
            redoStack = []; 
            updateAnalysis();
        }

        // Tap-To-Move Integration: We need to use `onMouseoverSquare` or custom logic?
        // Chessboard.js doesn't have native "onClick" unfortunately. 
        // We will bind click events to the DOM elements created by Chessboard.js.
        // But the best way with Chessboard.js is to rely on `onDragStart`.
        // Actually, to implement tap-to-move securely with Chessboard.js, we often need to hook into the DOM.
        
        // Let's rely on standard Draggable first, as adding robust Tap-To-Move to vanilla Chessboard.js 
        // without a wrapper can be tricky. However, the user EXPLICITLY requested it.
        // HACK: Bind click to the board container and calculate square.
        
        $(document).ready(function() {
             board = Chessboard('board', {
                draggable: true,
                position: 'start',
                onDrop: onDrop,
                pieceTheme: 'https://chessboardjs.com/img/chesspieces/wikipedia/{piece}.png'
            });
            
            // TAP TO MOVE BINDING
            $('#board').on('click', '.square-55d63', function() {
                var square = $(this).attr('data-square');
                onSquareClick(square);
            });
        });

    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
