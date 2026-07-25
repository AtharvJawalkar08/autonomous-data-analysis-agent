import requests
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")


def check_ollama_running() -> bool:
    try:
        response = requests.get(OLLAMA_HOST, timeout=3)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


if __name__ == "__main__":
    if check_ollama_running():
        print("✅ Ollama is running.")
    else:
        print("❌ Ollama is not reachable. Start it with: ollama serve")
