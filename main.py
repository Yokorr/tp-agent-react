# main.py
from agent import Agent

# On laisse le prompt vide pour Mistral.
# Ollama va injecter automatiquement ses propres instructions de reformatage d'outils.
SYSTEM_PROMPT = ""

agent = Agent(model="mistral", system_prompt=SYSTEM_PROMPT)

print("🤖 Agent ReAct Initialisé (Mode Natif). Tape 'exit' pour quitter.")

while True:
    try:
        user_input = input("\n> ")
        if user_input.lower() in {"exit", "quit"}:
            print("Au revoir !")
            break
        
        if not user_input.strip():
            continue
            
        response = agent.run(user_input)
        print(f"\n🤖: {response}")
        
    except KeyboardInterrupt:
        print("\nAu revoir !")
        break