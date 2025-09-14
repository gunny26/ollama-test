## Modelle nachinstallieren

<pre>
docker exec -it ollama ollama pull tinyllama
docker exec -it ollama ollama pull phi3
docker exec -it ollama ollama pull mistral
docker exec -it ollama ollama pull gemma:2b
</pre>

## Was bedeutet Quantifizierung bei Modellen

Aus den ursprünglich 32 Bit Float Gewichten wird die Bit Anzahl reduziert
und vielleicht auch zu einer Integer Zahl konvertiert.
Das verringert den Speicherbedarf, und beschleunigt die Berechung.

z.B. 32 Bit Float -> 8 Bit Float
z.B. 32 Bit Float -> 16 Bit Int

## Modellinformationen

docker exec -it ollama ollama list

<pre>
NAME                ID              SIZE      MODIFIED       
gemma:2b            b50d6c999e59    1.7 GB    4 minutes ago     
mistral:latest      6577803aa9a0    4.4 GB    7 minutes ago     
phi3:latest         4f2222927938    2.2 GB    13 minutes ago    
tinyllama:latest    2644915ede35    637 MB    13 minutes ago    
qwen2.5:0.5b        a8b0c5157701    397 MB    5 weeks ago       
phi3:mini           4f2222927938    2.2 GB    5 weeks ago       
llama3.2:1b         baf6a787fdff    1.3 GB    5 weeks ago  
</pre>

## Modell aktualisieren

docker exec -it ollama ollama pull phi3:mini

## Informationen über ein Modell holen

docker exec -it ollama ollama show llama3.2:latest

<pre>
  Model
    architecture        llama     
    parameters          3.2B      
    context length      131072    
    embedding length    3072      
    quantization        Q4_K_M    

  Capabilities
    completion    
    tools         

  Parameters
    stop    "<|start_header_id|>"    
    stop    "<|end_header_id|>"      
    stop    "<|eot_id|>"             

  License
    LLAMA 3.2 COMMUNITY LICENSE AGREEMENT                 
    Llama 3.2 Version Release Date: September 25, 2024    
</pre>

## Benchmark Ergebnisse

Auf meinem 10 Jahre alten Notebook mit i5
Zeigt auch eine Auswahl von Modellen die ich installiert habe

<pre>
------------------------------------------------------------
1. gemma3:270m          | 22.3 tok/s | 3.6s
2. qwen3:0.6b           | 14.0 tok/s | 14.5s
3. qwen2.5:0.5b         | 12.9 tok/s | 12.9s
4. smollm2:360m         | 11.2 tok/s | 46.9s
5. deepseek-r1:1.5b     | 7.4 tok/s | 49.4s
6. llama3.2:1b          | 5.3 tok/s | 20.9s
7. tinyllama:latest     | 5.2 tok/s | 8.4s
8. gemma:2b             | 2.8 tok/s | 19.6s
9. deepscaler:latest    | 1.8 tok/s | 148.3s
10. phi3:mini            | 1.3 tok/s | 82.3s
</pre>
