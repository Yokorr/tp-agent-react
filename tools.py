# tools.py
import os
from pathlib import Path
from datetime import datetime
import requests

# ==========================================
# 1. LOGIQUE DES FONCTIONS PYTHON
# ==========================================

def get_current_time(format_type: str = "complet") -> str:
    """Renvoie l'heure et la date courante formatée en français."""
    now = datetime.now()
    return now.strftime("Il est %Hh%M et %S secondes, et nous sommes le %d/%m/%Y.")

def list_directory(path: str) -> list[str]:
    """Liste les fichiers et dossiers d'un chemin donné."""
    try:
        return os.listdir(os.path.expanduser(path))
    except Exception as e:
        return [f"Erreur : Impossible de lire le dossier. {e}"]

def read_file(path: str) -> str:
    """Lit le contenu d'un fichier texte (max 4096 caractères)."""
    try:
        content = Path(os.path.expanduser(path)).read_text(encoding="utf-8")
        return content[:4096]
    except Exception as e:
        return f"Erreur de lecture du fichier : {e}"

def get_directory_size(path: str) -> str:
    """Calcule la taille totale d'un dossier en Mo (Outil Système)."""
    root_directory = Path(os.path.expanduser(path))
    if not root_directory.exists():
        return f"Erreur : Le dossier {path} n'existe pas."
    
    total_size = 0
    try:
        for p in root_directory.glob('**/*'):
            if p.is_file():
                total_size += p.stat().st_size
        size_in_mb = total_size / (1024 * 1024)
        return f"La taille totale de {path} est de {size_in_mb:.2f} Mo."
    except Exception as e:
        return f"Erreur lors du calcul de la taille : {e}"

def get_weather(city: str) -> str:
    """Récupère la météo actuelle pour une ville donnée (Outil API)."""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            current = data['current_condition'][0]
            temp = current['temp_C']
            return f"Météo à {city} : {temp}°C."
        return f"Impossible de récupérer la météo pour {city}."
    except Exception as e:
        return f"Erreur API météo : {e}"

# --- NOUVEL OUTIL API : WIKIPEDIA ---
def search_wikipedia(query: str) -> str:
    """Recherche et renvoie le résumé d'un article Wikipedia (Outil API)."""
    try:
        # Utilisation de l'API REST officielle de Wikipedia en français
        url = f"https://fr.wikipedia.org/api/rest_v1/page/summary/{query.replace(' ', '_')}"
        headers = {'User-Agent': 'MonAgentReAct/1.0 (contact@monagent.com)'}
        response = requests.get(url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('extract', "Aucun résumé trouvé.")
        elif response.status_code == 404:
            return f"Article '{query}' non trouvé sur Wikipedia."
        return f"Erreur API Wikipedia (Code {response.status_code})"
    except Exception as e:
        return f"Erreur de connexion à Wikipedia : {e}"


# Table de correspondance
TOOLS = {
    "get_current_time": get_current_time,
    "list_directory": list_directory,
    "read_file": read_file,
    "get_directory_size": get_directory_size,
    "get_weather": get_weather,
    "search_wikipedia": search_wikipedia, # Ajout de l'outil
}

# ==========================================
# 2. SCHÉMAS JSON POUR OLLAMA
# ==========================================

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Renvoie l'heure exacte, les minutes et la date du système.",
            "parameters": {
                "type": "object",
                "properties": {
                    "format_type": {"type": "string", "description": "Le type de format (ex: 'complet')"}
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "Liste les fichiers et dossiers présents dans un répertoire spécifié.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Le chemin du dossier à lister (ex: '.')"}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_directory_size",
            "description": "Calcule la taille totale en Mo de tous les fichiers d'un dossier.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Le chemin du dossier (ex: '.')"}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Donne la météo en temps réel (température) pour une ville.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "Le nom de la ville (ex: 'Paris')"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_wikipedia",
            "description": "Recherche un sujet sur Wikipedia et renvoie un résumé textuel.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Le sujet exact à rechercher (ex: 'Intelligence artificielle', 'France')"}
                },
                "required": ["query"],
            },
        },
    }
]