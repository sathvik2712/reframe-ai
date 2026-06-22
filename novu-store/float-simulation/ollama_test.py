import requests
import json

def test_ollama():
    print("Testing Ollama connection...")

    try:
        # Test if Ollama is running
        res = requests.get("http://localhost:11434/api/tags")
        if res.status_code == 200:
            models = res.json().get("models", [])
            print(f"✅ Ollama is running. Models available: {[m['name'] for m in models]}")
        else:
            print(f"❌ Ollama responded with status: {res.status_code}")
            return False
    except Exception as e:
        print(f"❌ Could not connect to Ollama: {e}")
        return False

    # Test a simple completion
    print("\nTesting Mistral completion...")
    payload = {
        "model": "mistral",
        "prompt": "Reply with only valid JSON: {\"status\": \"ok\", \"message\": \"hello\"}",
        "stream": False
    }

    try:
        res = requests.post("http://localhost:11434/api/generate", json=payload, timeout=30)
        if res.status_code == 200:
            response = res.json()
            print(f"✅ Mistral responded: {response['response'][:100]}")
            return True
        else:
            print(f"❌ Mistral error: {res.status_code}")
            return False
    except Exception as e:
        print(f"❌ Mistral call failed: {e}")
        return False

if __name__ == "__main__":
    test_ollama()