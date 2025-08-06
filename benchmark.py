#!/usr/bin/env python3
"""
Separates Benchmark-Skript für LLM Performance-Tests
"""
import sys
import os
# Import des Hauptclients
sys.path.append(os.path.dirname(__file__))
from llm_client import OllamaClient
import time

def compare_models():
    """Vergleicht die Performance verschiedener Modelle"""
    client = OllamaClient()
    
    if not client.check_connection():
        print("❌ Keine Verbindung zu Ollama!")
        return
    
    available_models = client.list_models()
    if not available_models:
        print("❌ Keine Modelle verfügbar!")
        return
    
    test_prompt = "Erkläre Machine Learning in 2-3 Sätzen."
    
    print("🏆 MODELL-VERGLEICH")
    print("="*60)
    
    results = []
    
    for model in available_models:
        print(f"\n🧪 Teste Modell: {model}")
        
        response, metrics = client.generate_response_with_metrics(
            test_prompt, model, verbose=False
        )
        
        if metrics:
            results.append((model, metrics))
            print(f"   ✅ {metrics['tokens_per_second']:.1f} tok/s")
        else:
            print(f"   ❌ Fehler beim Testen")
    
    # Ergebnisse sortieren nach Geschwindigkeit
    results.sort(key=lambda x: x[1]['tokens_per_second'], reverse=True)
    
    print(f"\n🏆 RANGLISTE:")
    print("-" * 60)
    for i, (model, metrics) in enumerate(results, 1):
        print(f"{i}. {model:<20} | {metrics['tokens_per_second']:.1f} tok/s | {metrics['total_time']:.1f}s")

def stress_test(model="llama3.2:1b", iterations=10):
    """Stress-Test für ein Modell"""
    client = OllamaClient()
    
    if not client.check_connection():
        print("❌ Keine Verbindung zu Ollama!")
        return
    
    prompt = "Schreibe eine kurze Geschichte über einen Roboter."
    
    print(f"💪 STRESS-TEST für {model}")
    print(f"🔄 {iterations} Iterationen")
    print("="*60)
    
    all_speeds = []
    all_times = []
    
    for i in range(iterations):
        print(f"Test {i+1}/{iterations}", end=" -> ")
        
        response, metrics = client.generate_response_with_metrics(
            prompt, model, verbose=False
        )
        
        if metrics:
            all_speeds.append(metrics['tokens_per_second'])
            all_times.append(metrics['total_time'])
            print(f"{metrics['tokens_per_second']:.1f} tok/s")
        else:
            print("Fehler")
        
        time.sleep(0.5)  # Kurze Pause
    
    if all_speeds:
        print(f"\n📊 STRESS-TEST ERGEBNISSE:")
        print("-" * 40)
        print(f"Durchschnitt: {sum(all_speeds)/len(all_speeds):.1f} tok/s")
        print(f"Maximum: {max(all_speeds):.1f} tok/s")
        print(f"Minimum: {min(all_speeds):.1f} tok/s")
        print(f"Standardabweichung: {(sum([(x - sum(all_speeds)/len(all_speeds))**2 for x in all_speeds])/len(all_speeds))**0.5:.1f}")
        
        # Stabilität bewerten
        stability = (min(all_speeds) / max(all_speeds)) * 100
        print(f"Stabilität: {stability:.1f}%")

def latency_test(model="llama3.2:1b"):
    """Testet die Latenz bei verschiedenen Prompt-Längen"""
    client = OllamaClient()
    
    if not client.check_connection():
        print("❌ Keine Verbindung zu Ollama!")
        return
    
    prompts = [
        "Hallo",  # Sehr kurz
        "Was ist KI?",  # Kurz
        "Erkläre Machine Learning in einem Absatz.",  # Mittel
        "Schreibe eine ausführliche Erklärung über Deep Learning, neuronale Netze und deren Anwendungen in der modernen KI-Forschung.",  # Lang
        "Erstelle einen detaillierten Artikel über die Geschichte der künstlichen Intelligenz, angefangen bei den ersten Rechenmaschinen bis hin zu modernen Large Language Models. Gehe dabei auf wichtige Meilensteine, Forscher und technologische Durchbrüche ein."  # Sehr lang
    ]
    
    print(f"⚡ LATENZ-TEST für {model}")
    print("="*60)
    
    for i, prompt in enumerate(prompts):
        prompt_len = len(prompt)
        print(f"\n🧪 Test {i+1}: Prompt-Länge {prompt_len} Zeichen")
        print(f"📝 Prompt: {prompt[:50]}...")
        
        response, metrics = client.generate_response_with_metrics(
            prompt, model, verbose=False
        )
        
        if metrics:
            print(f"   ⚡ {metrics['tokens_per_second']:.1f} tok/s | Zeit: {metrics['total_time']:.1f}s | Tokens: {metrics['tokens_generated']}")
        else:
            print("   ❌ Fehler")

def main():
    print("🚀 LLM BENCHMARK SUITE")
    print("="*50)
    print("1. 🏆 Modell-Vergleich")
    print("2. 💪 Stress-Test")
    print("3. ⚡ Latenz-Test")
    print("4. ❌ Beenden")
    
    choice = input("\nWähle Test (1-4): ").strip()
    
    if choice == "1":
        compare_models()
    elif choice == "2":
        model = input("Modell-Name (Enter für llama3.2:1b): ").strip() or "llama3.2:1b"
        try:
            iterations = int(input("Anzahl Tests (Enter für 10): ") or "10")
        except ValueError:
            iterations = 10
        stress_test(model, iterations)
    elif choice == "3":
        model = input("Modell-Name (Enter für llama3.2:1b): ").strip() or "llama3.2:1b"
        latency_test(model)
    elif choice == "4":
        print("👋 Auf Wiedersehen!")
    else:
        print("❌ Ungültige Auswahl")

if __name__ == "__main__":
    main()
