import requests
import time

def test_analyze():
    url = "http://localhost:5000/analyze"
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    data = {"fen": fen, "prev_eval": 0.3}
    
    try:
        print(f"Sending request to {url}...")
        res = requests.post(url, json=data)
        
        if res.status_code == 200:
            json_data = res.json()
            print("Response:", json_data)
            
            # Check for new keys
            if 'best_from' in json_data and 'best_to' in json_data:
                print("SUCCESS: Found 'best_from' and 'best_to'")
            else:
                print("FAILURE: Missing new keys")
                
            # Check for accuracy logic (rough check)
            if 'accuracy' in json_data:
                print(f"Accuracy: {json_data['accuracy']}")
            else:
                print("FAILURE: Missing accuracy")
        else:
            print(f"FAILURE: Status {res.status_code}")
            
    except Exception as e:
        print(f"FAILURE: {e}")

if __name__ == "__main__":
    time.sleep(2)
    test_analyze()
