
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Charger le fichier .env situé à la racine du projet
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def ask_llm(system_prompt: str, facts: str):
    """
    Interroge Gemini pour enrichir les analyses des agents.
    Retourne None si le LLM est indisponible.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("LLM indisponible : GOOGLE_API_KEY non configurée.")
        return None

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=api_key,
            temperature=0
        )

        response = llm.invoke([
            ("system", system_prompt),
            ("human", facts)
        ])

        return response.content

    except Exception as e:
        print(f"Erreur Gemini : {type(e).__name__}: {e}")
        return None
