import google.generativeai as genai
import os
from dotenv import load_dotenv

# Charge la clé
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("Erreur : Pas de clé API trouvée dans .env")
else:
    genai.configure(api_key=api_key)
    print("--- Recherche des modèles disponibles pour ta clé ---")
    try:
        for m in genai.list_models():
            # On cherche uniquement les modèles capables de générer du texte (generateContent)
            if 'generateContent' in m.supported_generation_methods:
                print(f"Modèle trouvé : {m.name}")
    except Exception as e:
        print(f"Erreur de connexion : {e}")