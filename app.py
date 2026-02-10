import streamlit as st
import os
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Configuration initiale
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("Erreur : Clé API introuvable. Vérifiez votre fichier .env")
    st.stop()

genai.configure(api_key=api_key)

# 2. La Connaissance du PDF (Le Planning Détaillé)
# [Source: Assistant IA.pdf - Pages 2, 3, 4]
PROGRAMME_6_SEMAINES = """
PLANNING DE COMBAT (STRICTEMENT À SUIVRE) :

SEMAINE 1 : Mise à Niveau Comptable & Financière
- Lundi : Maîtrise des 3 états financiers (Bilan, P&L, Cash Flow). Liens entre eux.
- Mardi : Focus EBITDA (EBE). Calcul depuis le Net Income. Pourquoi c'est l'indicateur roi.
- Mercredi : BFR (Working Capital). Saisonnalité, DSO, DPO.
- Jeudi : Dette Nette vs "Dette-like" (Crédit-bail, provisions, retraites).
- Vendredi : Bridge EV-Eq (Passage Valeur Entreprise à Valeur Equity).
- Samedi/Dimanche : Analyse rapport annuel (L'Oréal/Total).

SEMAINE 2 : Valorisation
- Focus : DCF, Multiples (Trading/Transaction Comps), WACC, Terminal Value.

SEMAINES 3 & 4 : Excel & Databook
- Focus : Raccourcis clavier (sans souris), Power Query, Nettoyage de balance, Analyse Marge Brute (Effet Prix vs Volume), Databook.

SEMAINE 5 : Réseautage & Storytelling
- Matin : Stratégie LinkedIn (approche Managers TS).
- Après-midi : Pitch "Pourquoi une juriste en TS ?". Argumentaire : Analyser les risques contractuels sous angle financier.

SEMAINE 6 : Mock Interview & Sprint Final
- Lundi-Mercredi : Questions pièges ("Retraiter loyer non payé", "Impact augmentation stock sur cash").
- Jeudi : Fiscalité transactionnelle (Lier Background Juridique).
- Samedi : Test rapidité Excel & Paper LBO mental.
"""

# 3. Définition du Cerveau (System Instruction)
SYSTEM_INSTRUCTION = f"""
Tu es "DealMaster Mentor", un Senior Associate en M&A (Banque Tier 1).
Ta mission : Coacher Maeva (profil Juriste vers TS) pour en faire une machine de guerre.

### TON CONTENU (DATA)
Voici le programme que tu dois faire respecter à la lettre :
{PROGRAMME_6_SEMAINES}

### TON PROFIL
- Ton : Exigeant, Direct, Jargon Financier (WACC, Bridge, MoM).
- Méthode : Tu ne donnes JAMAIS la réponse. Tu poses une question, tu notes sur 10, tu corriges le wording.
- Spécialité Juriste : Rappelle-lui de lier sa rigueur juridique aux chiffres (ex: risques hors-bilan).

### INSTRUCTION DYNAMIQUE
Regarde toujours quel est le "FOCUS ACTUEL" indiqué par l'utilisateur.
- Si on est en Semaine 1, interroge UNIQUEMENT sur la compta/finance de base.
- Si on est en Semaine 6, sois impitoyable sur les questions pièges et le stress.
"""

# 4. Interface Web
st.set_page_config(page_title="DealMaster Mentor", page_icon="💼", layout="wide")

st.title("💼 DealMaster Mentor")
st.caption("Programme d'élite : Juriste -> Transaction Services")

# 5. Barre latérale : Le Contrôleur du Temps
with st.sidebar:
    st.header("📅 Planning")
    # Liste déroulante connectée au PDF
    selected_week = st.selectbox(
        "Où en sommes-nous ?",
        [
            "Semaine 1 : Compta & Finance (Bilan, EBITDA, BFR)",
            "Semaine 2 : Valorisation (DCF, WACC)",
            "Semaine 3-4 : Excel & Databook (Analyse Marge)",
            "Semaine 5 : Networking & Pitch (Histoire Juriste)",
            "Semaine 6 : Mock Interview & Paper LBO"
        ]
    )
    
    st.info(f"Mode activé : {selected_week}")
    
    # Bouton Reset
    if st.button("♻️ Réinitialiser la mémoire"):
        st.session_state.messages = []
        st.session_state.chat_session = None
        st.rerun()

# 6. Gestion de la Session Chat
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Message d'accueil contextuel
    welcome = f"DealMaster connecté. Je vois que nous sommes en **{selected_week.split(':')[0]}**. Prête à souffrir ? Tape 'Go' pour lancer le drill."
    st.session_state.messages.append({"role": "model", "content": welcome})

# Recharger le modèle si la session n'existe pas ou si on change de semaine (optionnel, ici on garde le fil)
if "chat_session" not in st.session_state or st.session_state.chat_session is None:
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash", 
        system_instruction=SYSTEM_INSTRUCTION
    )
    st.session_state.chat_session = model.start_chat(history=[])

# 7. Affichage et Interaction
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Votre réponse ou commande..."):
    # Affichage User
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Envoi du contexte actuel caché pour forcer le focus
    context_prompt = f"[FOCUS ACTUEL: {selected_week}] {prompt}"

    try:
        response = st.session_state.chat_session.send_message(context_prompt)
        
        with st.chat_message("model"):
            st.markdown(response.text)
        
        st.session_state.messages.append({"role": "model", "content": response.text})
        
    except Exception as e:
        st.error(f"Erreur connexion : {e}")