"""Configuration centralisée (lue depuis le fichier .env)."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

TAILLE_MAX_CV = 10 * 1024 * 1024  # 10 Mo

ORIGINES_AUTORISEES = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    if o.strip()
]

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "").strip().lower()
LLM_MODEL = os.getenv("LLM_MODEL", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").strip()  # pour une API compatible OpenAI
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "hash").strip().lower()  # hash | sbert

MODELES_PAR_DEFAUT = {
    "anthropic": "claude-sonnet-5-5",
    "openai": "gpt-4o-mini",
    "gemini": "gemini-2.0-flash",
    "groq": "llama-3.3-70b-versatile",
}


def detecter_fournisseur() -> str:
    """Retourne le fournisseur LLM, ou '' si aucune clé exploitable n'est configurée."""
    # une vraie clé fait plus de 20 caractères : en dessous, c'est un texte de remplacement
    if len(LLM_API_KEY) < 20:
        return ""
    if LLM_PROVIDER:
        return LLM_PROVIDER
    if LLM_API_KEY.startswith("sk-ant"):
        return "anthropic"
    if LLM_API_KEY.startswith("AIza"):
        return "gemini"
    if LLM_API_KEY.startswith("gsk_"):
        return "groq"
    return "openai"
