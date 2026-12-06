import os
from chemistry_engine.paths import find_aizynth_exe


def system_status(request):
    aiz = find_aizynth_exe() is not None

    return {
        "engine_ready": aiz,
        "sys_status": [
            ("Moteur chimique (RDKit)", True),
            ("AiZynthFinder", aiz),
            ("Gemini (clé détectée)", bool(os.getenv("GOOGLE_API_KEY"))),
        ],
    }