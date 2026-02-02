import os
os.environ['OLLAMA_HOST'] = '127.0.0.1:11434' 
import datetime
import subprocess
import webbrowser
import json  # Aggiunto per gestire i parametri
import ollama
import urllib.parse 

# --- DEFINIZIONE TOOL ---

def get_datetime():
    now = datetime.datetime.now()
    return f"Oggi è il {now.strftime('%d/%m/%Y')} e sono le ore {now.strftime('%H:%M:%S')}."

def list_files():
    try:
        files = os.listdir('.')
        return "File nella cartella attuale: " + ", ".join(files)
    except Exception as e:
        return f"Errore nella lettura file: {e}"

def launch_chrome():
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(chrome_path):
        subprocess.Popen([chrome_path])
        return "Ho avviato Google Chrome."
    else:
        webbrowser.open("https://www.google.com")
        return "Chrome non trovato, usato browser predefinito."

def google_search(query):
    if not query: 
        return "Nessuna query fornita."
    
    # Formatta la query per l'URL (es. trasforma gli spazi in + o %20)
    query_encoded = urllib.parse.quote(query)
    
    # URL CORRETTO: deve contenere /search?q=
    url = f"https://www.google.com{query_encoded}"
    
    webbrowser.open(url)
    return f"Ho cercato '{query}' su Google."

# --- LOGICA DI ESECUZIONE TOOL ---

def process_tool_call(tool_call):
    name = tool_call.get('function', {}).get('name')
    args = tool_call.get('function', {}).get('arguments', {})

    # Fix per Ollama: se args è una stringa, convertila in dizionario
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except:
            args = {}

    if name == "get_datetime":
        return get_datetime()
    elif name == "list_files":
        return list_files()
    elif name == "launch_chrome":
        return launch_chrome()
    elif name == "google_search":
        return google_search(args.get('query', ''))
    return "Tool non riconosciuto."

# --- CONFIGURAZIONE ---

# Assicurati di aver scaricato questo modello con: ollama pull hadad/LFM2.5-1.2B:Q8_0
MODEL = "lfm2.5-thinking"  # "hadad/LFM2.5-1.2B:Q8_0"

tools_definition = [
    {"type": "function", "function": {"name": "get_datetime", "description": "Restituisce data e ora."}},
    {"type": "function", "function": {"name": "list_files", "description": "Elenca i file locali."}},
    {"type": "function", "function": {"name": "launch_chrome", "description": "Apre Chrome."}},
    {
        "type": "function", 
        "function": {
            "name": "google_search",
            "description": "Cerca un argomento specifico su Google.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "L'argomento da cercare"}
                },
                "required": ["query"]
            }
        }
    }
]

def chat():
    print(f"--- Assistente LiquidAI Pronto ---")
    while True:
        try:
            user_input = input("\nTu: ")
            if user_input.lower() in ["esci", "exit"]: break
            if not user_input.strip(): continue

            response = ollama.chat(
                model=MODEL, 
                messages=[{'role': 'user', 'content': user_input}], 
                tools=tools_definition
            )

            # Controllo se ci sono chiamate a tool
            message = response.get('message', {})
            if message.get('tool_calls'):
                for call in message['tool_calls']:
                    result = process_tool_call(call)
                    print(f"Assistente: {result}")
            else:
                print(f"Assistente: {message.get('content', 'Non so come rispondere.')}")
        
        except Exception as e:
            print(f"Errore durante l'esecuzione: {e}")

if __name__ == "__main__":
    os.environ['OLLAMA_HOST'] = '127.0.0.1:11434'
    chat()
