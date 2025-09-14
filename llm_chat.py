#!/usr/bin/env python3
import requests
import json
import sys

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
    
    def check_connection(self):
        """Prüft ob Ollama erreichbar ist"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def list_models(self):
        """Listet verfügbare Modelle auf"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
        except requests.exceptions.RequestException:
            return []
        return []
    
    def generate_response(self, prompt, model="llama3.2:1b"):
        """Sendet Prompt an LLM und gibt Antwort zurück"""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9
            }
        }
        
        try:
            print(f"Sende Anfrage an {self.api_url}...")
            response = requests.post(
                self.api_url, 
                json=payload, 
                timeout=120  # 2 Minuten Timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', 'Keine Antwort erhalten')
            else:
                return f"Fehler: HTTP {response.status_code} - {response.text}"
                
        except requests.exceptions.RequestException as e:
            return f"Verbindungsfehler: {e}"

def main():
    # Konfiguration
    MODEL = "llama3.2:1b"  # Kleines, speichersparendes Modell
    MODEL = "phi3:mini"  # Kleines, speichersparendes Modell
    MODEL = "qwen2.5:0.5b"

    client = OllamaClient()

    # Verbindung prüfen
    if not client.check_connection():
        print("Keine Verbindung zu Ollama möglich!")
        print("Stelle sicher, dass Docker läuft und das Modell geladen ist.")
        print("Führe aus: docker-compose up -d && docker exec -it <container-name> ollama pull llama3.2:1b")
        sys.exit(1)

    print("Verbindung zu Ollama erfolgreich!")

    # Verfügbare Modelle anzeigen
    models = client.list_models()
    if models:
        print(f"📋 Verfügbare Modelle: {', '.join(models)}")
        if MODEL not in models:
            print(f"⚠️  Modell {MODEL} nicht gefunden. Verwende erstes verfügbares Modell.")
            print(f"docker exec -it $(docker-compose ps -q ollama) ollama pull {MODEL}")
            MODEL = models[0] if models else MODEL
    else:
        print(f"⚠️  Keine Modelle gefunden. Versuche trotzdem mit {MODEL}...")

    while True:
        print(f"\n🤖 Verwende Modell: {MODEL}")
        prompt = input(f" was möchtest du wissen:")
        print("\n" + "="*50)

        # LLM-Anfrage senden
        response = client.generate_response(prompt, MODEL)

        print("🤖 LLM Antwort:")
        print("-" * 30)
        print(response)
        print("-" * 30)

if __name__ == "__main__":
    main()
