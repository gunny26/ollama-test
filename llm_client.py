#!/usr/bin/env python3
import requests
import json
import sys
import time
import re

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
    
    def generate_response_with_metrics(self, prompt, model="llama3.2:1b", verbose=True):
        """Sendet Prompt an LLM und misst Performance-Metriken"""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9
            }
        }
        
        start_time = time.time()
        
        try:
            if verbose:
                print(f"⏱️  Sende Anfrage an {self.api_url}...")
                print(f"📊 Prompt-Länge: {len(prompt)} Zeichen")
            
            response = requests.post(
                self.api_url, 
                json=payload, 
                timeout=300
            )
            
            end_time = time.time()
            total_time = end_time - start_time
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', 'Keine Antwort erhalten')
                
                # Performance-Metriken berechnen
                metrics = self._calculate_metrics(data, response_text, total_time, verbose)
                
                return response_text, metrics
            else:
                return f"Fehler: HTTP {response.status_code} - {response.text}", None
                
        except requests.exceptions.RequestException as e:
            return f"Verbindungsfehler: {e}", None
    
    def _calculate_metrics(self, response_data, response_text, total_time, verbose=True):
        """Berechnet Performance-Metriken aus der API-Antwort"""
        metrics = {
            'total_time': total_time,
            'response_length_chars': len(response_text),
            'response_length_words': len(response_text.split()),
            'tokens_generated': 0,
            'tokens_per_second': 0,
            'chars_per_second': len(response_text) / total_time,
            'words_per_second': len(response_text.split()) / total_time,
        }
        
        # Ollama liefert manchmal Token-Informationen
        if 'eval_count' in response_data:
            metrics['tokens_generated'] = response_data['eval_count']
            metrics['tokens_per_second'] = response_data['eval_count'] / total_time
            
        if 'eval_duration' in response_data:
            # eval_duration ist in Nanosekunden
            eval_time_seconds = response_data['eval_duration'] / 1e9
            if eval_time_seconds > 0:
                metrics['pure_generation_time'] = eval_time_seconds
                if 'eval_count' in response_data:
                    metrics['tokens_per_second_pure'] = response_data['eval_count'] / eval_time_seconds
        
        # Token-Schätzung falls nicht verfügbar (grobe Schätzung: ~4 Zeichen = 1 Token)
        if metrics['tokens_generated'] == 0:
            estimated_tokens = len(response_text) // 4
            metrics['tokens_generated'] = estimated_tokens
            metrics['tokens_per_second'] = estimated_tokens / total_time
        
        if verbose:
            self._print_metrics(metrics, response_data)
        
        return metrics
    
    def _print_metrics(self, metrics, response_data):
        """Gibt Performance-Metriken formatiert aus"""
        print("\n" + "="*60)
        print("📊 PERFORMANCE-METRIKEN")
        print("="*60)
        
        print(f"⏱️  Gesamtzeit: {metrics['total_time']:.2f}s")
        
        if 'pure_generation_time' in metrics:
            print(f"🔥 Reine Generierungszeit: {metrics['pure_generation_time']:.2f}s")
        
        print(f"📝 Antwort-Länge: {metrics['response_length_chars']} Zeichen, {metrics['response_length_words']} Wörter")
        print(f"🎯 Generierte Tokens: {metrics['tokens_generated']}")
        
        print(f"\n🚀 GESCHWINDIGKEITS-METRIKEN:")
        print(f"   • Tokens/Sekunde: {metrics['tokens_per_second']:.1f} tok/s")
        
        if 'tokens_per_second_pure' in metrics:
            print(f"   • Tokens/Sekunde (reine Gen.): {metrics['tokens_per_second_pure']:.1f} tok/s")
        
        print(f"   • Zeichen/Sekunde: {metrics['chars_per_second']:.1f} chars/s")
        print(f"   • Wörter/Sekunde: {metrics['words_per_second']:.1f} words/s")
        
        # Zusätzliche Ollama-Metriken falls verfügbar
        if 'prompt_eval_count' in response_data:
            print(f"\n🔍 DETAILLIERTE METRIKEN:")
            print(f"   • Prompt Tokens: {response_data.get('prompt_eval_count', 'N/A')}")
            print(f"   • Prompt Verarbeitung: {response_data.get('prompt_eval_duration', 0) / 1e9:.2f}s")
            print(f"   • Load Zeit: {response_data.get('load_duration', 0) / 1e9:.2f}s")
        
        print("="*60)
    
    def benchmark_model(self, model="llama3.2:1b", test_prompts=None):
        """Führt einen Benchmark mit verschiedenen Prompts durch"""
        if test_prompts is None:
            test_prompts = [
                "Erkläre Machine Learning in einem Satz.",
                "Was ist Python? Schreibe 2-3 Sätze.",
                "Erkläre den Unterschied zwischen KI und Machine Learning in einem Absatz.",
                "Schreibe eine kurze Geschichte über einen Roboter (3-4 Sätze).",
                "Erkläre Quantencomputing ausführlich mit Beispielen und Anwendungen."
            ]
        
        print(f"🎯 BENCHMARK für Modell: {model}")
        print("="*70)
        
        all_metrics = []
        
        for i, prompt in enumerate(test_prompts, 1):
            print(f"\n🧪 Test {i}/{len(test_prompts)}")
            print(f"📝 Prompt: {prompt[:50]}...")
            
            response, metrics = self.generate_response_with_metrics(prompt, model, verbose=False)
            
            if metrics:
                all_metrics.append(metrics)
                print(f"✅ {metrics['tokens_per_second']:.1f} tok/s | {metrics['total_time']:.1f}s | {metrics['tokens_generated']} tokens")
            else:
                print("❌ Fehler bei der Messung")
            
            time.sleep(1)  # Kurze Pause zwischen Tests
        
        # Durchschnittswerte berechnen
        if all_metrics:
            self._print_benchmark_summary(all_metrics, model)
        
        return all_metrics
    
    def _print_benchmark_summary(self, all_metrics, model):
        """Gibt Benchmark-Zusammenfassung aus"""
        avg_tokens_per_sec = sum(m['tokens_per_second'] for m in all_metrics) / len(all_metrics)
        avg_total_time = sum(m['total_time'] for m in all_metrics) / len(all_metrics)
        avg_tokens = sum(m['tokens_generated'] for m in all_metrics) / len(all_metrics)
        
        min_speed = min(m['tokens_per_second'] for m in all_metrics)
        max_speed = max(m['tokens_per_second'] for m in all_metrics)
        
        print(f"\n" + "="*70)
        print(f"📊 BENCHMARK-ZUSAMMENFASSUNG für {model}")
        print("="*70)
        print(f"🎯 Durchschnittliche Geschwindigkeit: {avg_tokens_per_sec:.1f} tok/s")
        print(f"⚡ Schnellste Generation: {max_speed:.1f} tok/s")
        print(f"🐌 Langsamste Generation: {min_speed:.1f} tok/s")
        print(f"⏱️  Durchschnittliche Zeit: {avg_total_time:.1f}s")
        print(f"📝 Durchschnittliche Token: {avg_tokens:.0f}")
        
        # Performance-Einordnung
        if avg_tokens_per_sec > 50:
            rating = "🚀 Exzellent (GPU)"
        elif avg_tokens_per_sec > 20:
            rating = "⚡ Sehr gut (GPU/starke CPU)"
        elif avg_tokens_per_sec > 10:
            rating = "✅ Gut (CPU)"
        elif avg_tokens_per_sec > 5:
            rating = "🔄 Akzeptabel (schwächere CPU)"
        else:
            rating = "🐌 Langsam (sehr schwache CPU)"
        
        print(f"🏆 Performance-Bewertung: {rating}")
        print("="*70)

def main():
    # Konfiguration
    MODEL = "llama3.2:1b"  # Kleines, speichersparendes Modell
    PROMPT = """Erkläre mir in einem kurzen Absatz, was Machine Learning ist."""
    
    client = OllamaClient()
    
    # Verbindung prüfen
    if not client.check_connection():
        print("❌ Keine Verbindung zu Ollama möglich!")
        print("Stelle sicher, dass Docker läuft und das Modell geladen ist.")
        print("Führe aus: docker-compose up -d && docker exec -it <container-name> ollama pull llama3.2:1b")
        sys.exit(1)
    
    print("✅ Verbindung zu Ollama erfolgreich!")
    
    # Verfügbare Modelle anzeigen
    models = client.list_models()
    if models:
        print(f"📋 Verfügbare Modelle: {', '.join(models)}")
        if MODEL not in models:
            print(f"⚠️  Modell {MODEL} nicht gefunden. Verwende erstes verfügbares Modell.")
            MODEL = models[0] if models else MODEL
    else:
        print(f"⚠️  Keine Modelle gefunden. Versuche trotzdem mit {MODEL}...")
    
    print(f"\n🤖 Verwende Modell: {MODEL}")
    
    # Menü anzeigen
    while True:
        print(f"\n" + "="*50)
        print("🚀 LLM PERFORMANCE TESTER")
        print("="*50)
        print("1. 📝 Einzelne Anfrage mit Metriken")
        print("2. 🏃 Schneller Benchmark (5 Tests)")
        print("3. 🧪 Eigenen Prompt testen") 
        print("4. 🔄 Modell wechseln")
        print("5. ❌ Beenden")
        
        choice = input("\nWähle eine Option (1-5): ").strip()
        
        if choice == "1":
            print(f"\n📝 Teste mit Standard-Prompt: {PROMPT}")
            response, metrics = client.generate_response_with_metrics(PROMPT, MODEL)
            
            print("🤖 LLM Antwort:")
            print("-" * 30)
            print(response)
            print("-" * 30)
            
        elif choice == "2":
            print(f"\n🏃 Führe Benchmark mit Modell {MODEL} durch...")
            client.benchmark_model(MODEL)
            
        elif choice == "3":
            custom_prompt = input("Gib deinen Prompt ein: ").strip()
            if custom_prompt:
                response, metrics = client.generate_response_with_metrics(custom_prompt, MODEL)
                
                print("🤖 LLM Antwort:")
                print("-" * 30)
                print(response)
                print("-" * 30)
            
        elif choice == "4":
            print("\n📋 Verfügbare Modelle:")
            models = client.list_models()
            if models:
                for i, model in enumerate(models, 1):
                    print(f"{i}. {model}")
                try:
                    model_choice = int(input("Wähle Modell-Nummer: ")) - 1
                    if 0 <= model_choice < len(models):
                        MODEL = models[model_choice]
                        print(f"✅ Modell gewechselt zu: {MODEL}")
                    else:
                        print("❌ Ungültige Auswahl")
                except ValueError:
                    print("❌ Ungültige Eingabe")
            else:
                print("❌ Keine Modelle verfügbar")
            
        elif choice == "5":
            print("👋 Auf Wiedersehen!")
            break
            
        else:
            print("❌ Ungültige Auswahl. Bitte 1-5 wählen.")

if __name__ == "__main__":
    main()
