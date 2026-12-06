import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Charger le fichier .env depuis la racine du projet
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def ask_llm(system_prompt: str, facts: str):
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("LLM indisponible : GOOGLE_API_KEY non configurée.")
        return None

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=api_key
        )

        response = llm.invoke([
            ("system", system_prompt),
            ("human", facts)
        ])

        content = response.content

        # Normaliser la réponse en texte
        if isinstance(content, str):
            return content

        if isinstance(content, list):
            return "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict) and block.get("type") == "text"
            )

        return str(content)

    except Exception as e:
        print(f"LLM indisponible : {e}")
        return None