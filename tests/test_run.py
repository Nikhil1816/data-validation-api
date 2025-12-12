import json
import requests

BASE = "http://127.0.0.1:8000/validate"

def run_sample(path):
    with open(path) as f:
        payload = json.load(f)
    r = requests.post(BASE, json=payload)
    print("===", path, "status:", r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception:
        print(r.text)

if __name__ == "__main__":
    run_sample("samples/valid.json")
    run_sample("samples/invalid.json")
