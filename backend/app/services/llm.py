"""Appel au LLM (Anthropic, OpenAI, Gemini, Groq ou API compatible OpenAI) via httpx.

Si aucune clé n'est configurée, l'application reste utilisable en « mode heuristique »
(extraction par règles) : les appelants testent llm_disponible().
"""
import json
import re
import time

import httpx

from app import config


class LLMError(Exception):
    pass


def llm_disponible() -> bool:
    return bool(config.detecter_fournisseur())


def info_llm() -> dict:
    fournisseur = config.detecter_fournisseur()
    if not fournisseur:
        return {"actif": False, "fournisseur": None, "modele": None}
    return {"actif": True, "fournisseur": fournisseur, "modele": _modele(fournisseur)}


def _modele(fournisseur: str) -> str:
    return config.LLM_MODEL or config.MODELES_PAR_DEFAUT.get(fournisseur, "gpt-4o-mini")


def _extraire_json(texte: str):
    texte = texte.strip()
    texte = re.sub(r"^```(?:json)?\s*|\s*```$", "", texte, flags=re.IGNORECASE)
    try:
        return json.loads(texte)
    except json.JSONDecodeError:
        pass
    debut = min([i for i in (texte.find("{"), texte.find("[")) if i != -1], default=-1)
    fin = max(texte.rfind("}"), texte.rfind("]"))
    if debut != -1 and fin > debut:
        try:
            return json.loads(texte[debut : fin + 1])
        except json.JSONDecodeError:
            pass
    raise LLMError("Réponse du LLM non exploitable (JSON invalide)")


def _requete(fournisseur: str, systeme: str, utilisateur: str, max_tokens: int) -> str:
    modele = _modele(fournisseur)
    cle = config.LLM_API_KEY

    if fournisseur == "anthropic":
        r = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": cle, "anthropic-version": "2023-06-01"},
            json={
                "model": modele,
                "max_tokens": max_tokens,
                "temperature": 0,
                "system": systeme,
                "messages": [{"role": "user", "content": utilisateur}],
            },
            timeout=90,
        )
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json()["content"] if b.get("type") == "text")

    if fournisseur == "gemini":
        r = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{modele}:generateContent",
            headers={"x-goog-api-key": cle},
            json={
                "systemInstruction": {"parts": [{"text": systeme}]},
                "contents": [{"role": "user", "parts": [{"text": utilisateur}]}],
                "generationConfig": {
                    "temperature": 0,
                    "maxOutputTokens": max_tokens,
                    "responseMimeType": "application/json",
                },
            },
            timeout=90,
        )
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    # openai, groq ou toute API compatible OpenAI
    bases = {"openai": "https://api.openai.com/v1", "groq": "https://api.groq.com/openai/v1"}
    base = config.LLM_BASE_URL or bases.get(fournisseur, bases["openai"])
    r = httpx.post(
        f"{base.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {cle}"},
        json={
            "model": modele,
            "temperature": 0,
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": systeme},
                {"role": "user", "content": utilisateur},
            ],
        },
        timeout=90,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def appeler_json(systeme: str, utilisateur: str, max_tokens: int = 3000):
    """Appelle le LLM et renvoie la réponse décodée (dict ou list). Lève LLMError en cas d'échec."""
    fournisseur = config.detecter_fournisseur()
    if not fournisseur:
        raise LLMError("Aucune clé LLM configurée")

    derniere = None
    for tentative in range(3):
        try:
            return _extraire_json(_requete(fournisseur, systeme, utilisateur, max_tokens))
        except httpx.HTTPStatusError as e:
            derniere = LLMError(f"Erreur API {e.response.status_code}")
            if e.response.status_code in (401, 403):  # clé invalide : inutile de réessayer
                break
        except (httpx.HTTPError, KeyError, IndexError, LLMError) as e:
            derniere = e if isinstance(e, LLMError) else LLMError(f"Appel LLM impossible : {e}")
        time.sleep(1.5 * (tentative + 1))
    raise derniere or LLMError("Échec de l'appel LLM")
