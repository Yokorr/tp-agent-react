# agent.py
import json
import re
from ollama import chat
from tools import TOOLS, TOOLS_SCHEMA

class Agent:
    def __init__(self, model: str = "mistral", system_prompt: str = ""):
        self.model = model
        self.history = []
        if system_prompt:
            self.history.append({"role": "system", "content": system_prompt})
        self.max_iterations = 10

    def run(self, user_input: str) -> str:
        # Nouvelle requête utilisateur
        self.history.append({"role": "user", "content": user_input})
        
        for iteration in range(self.max_iterations):
            response = chat(
                model=self.model,
                messages=self.history,
                tools=TOOLS_SCHEMA
            )
            
            msg = response["message"]
            self.history.append(msg)
            
            content = msg.get("content", "")
            tool_calls = msg.get("tool_calls", [])
            
            # --- Système de secours (Regex) si Mistral écrit le JSON des outils en texte brut ---
            if not tool_calls and content:
                json_match = re.search(r'\[\s*\{.*\}\s*\]', content, re.DOTALL)
                if json_match:
                    try:
                        parsed_calls = json.loads(json_match.group(0))
                        if isinstance(parsed_calls, list):
                            tool_calls = [{"function": item} for item in parsed_calls]
                    except Exception:
                        pass

            # Si l'IA n'exécute aucun outil lors de cette itération, c'est sa réponse finale
            if not tool_calls:
                return content
            
            # Si des outils sont demandés, on les exécute TOUS avant de relancer l'itération suivante
            for call in tool_calls:
                self._execute_tool(call)
                
            # La boucle reprend : l'historique contient maintenant les réponses des outils.
            # L'IA verra les vrais résultats au prochain tour et formulera sa conclusion.

    def _execute_tool(self, call: dict):
        func_data = call.get("function", call)
        fn_name = func_data.get("name")
        fn_args = func_data.get("arguments", {})
        
        if isinstance(fn_args, str):
            try:
                fn_args = json.loads(fn_args)
            except Exception:
                fn_args = {}

        # Ces logs te PROUVENT que le code Python tourne réellement sur ta machine
        print(f"\n🔧 [LOG AGENT] Déclenchement de l'outil : {fn_name}({fn_args})")
        
        if fn_name not in TOOLS:
            result = f"Erreur : Outil inconnu '{fn_name}'"
        else:
            try:
                result = TOOLS[fn_name](**fn_args)
            except Exception as e:
                result = f"Erreur lors de l'exécution de {fn_name} : {e}"
        
        print(f"📥 [LOG AGENT] Résultat de l'outil obtenu : {result}")
        
        self.history.append({
            "role": "tool",
            "content": str(result),
            "name": fn_name,
        })