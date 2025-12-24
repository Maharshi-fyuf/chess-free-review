import requests
import time

def test_analyze():
    url = "http://localhost:5000/analyze"
    # Starting position
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    data = {"fen": fen, "prev_eval": 0.3}
    
    try:
        start = time.time()
        print(f"Sending request to {url}...")
        res = requests.post(url, json=data)
        elapsed = time.time() - start
        
        print(f"Response status: {res.status_code}")
        if res.status_code == 200:
            json_data = res.json()
            print("Response JSON keys:", json_data.keys())
            print("Score:", json_data.get('score'))
            print("Accuracy:", json_data.get('accuracy'))
            print("Best Move From:", json_data.get('best_move_from'))
            print("Best Move To:", json_data.get('best_move_to'))
            print(f"Request took {elapsed:.2f} seconds")
            
            if 'best_move_from' in json_data and 'best_move_to' in json_data:
                print("SUCCESS: 'best_move_from' and 'best_move_to' are present.")
            else:
                print("FAILURE: Missing best move keys.")
        else:
            print("FAILURE: Non-200 status code.")
            print(res.text)
            
    except Exception as e:
        print(f"FAILURE: Exception occurred - {e}")

if __name__ == "__main__":
    # Wait a bit for server to start
    time.sleep(2)
    test_analyze()
