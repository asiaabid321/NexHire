"""Analyse d'une offre d'emploi : extraction des critères (LLM ou règles)."""
import re

from app.services import llm
from app.services.cv_parser import detecter_technologies
from app.services.textes import normaliser

SYSTEME = (
    "Tu es un assistant RH. Tu extrais les critères de sélection d'une offre d'emploi. "
    "N'invente aucun critère absent de l'offre. Réponds uniquement par un objet JSON."
)

PROMPT = """Analyse cette offre et extrais ses critères au format JSON exact :
{{
 "competences_obligatoires": ["compétences indispensables, courtes (1 à 4 mots)"],
 "competences_souhaitees": ["compétences appréciées / atouts"],
 "technologies": ["langages, frameworks, outils, bases de données demandés"],
 "experience": {{"annees_min": nombre d'années minimum ou null, "description": "ex: 3 ans en développement web"}},
 "etudes": {{"niveau": "ex: Bac+5, Licence, Master, Ingénieur", "description": ""}}
}}

Titre : {titre}
Description : {description}
Compétences indiquées par le recruteur : {competences}
Expérience indiquée par le recruteur : {experience}"""


def _dedoublonner(liste: list[str]) -> list[str]:
    vus, res = set(), []
    for x in liste:
        x = str(x).strip(" .;-•")
        if x and normaliser(x) not in vus and len(x) <= 80:
            vus.add(normaliser(x))
            res.append(x)
    return res


def _annees(texte: str) -> float | None:
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:\+\s*)?(?:ans?|annees?|years?)", normaliser(texte))
    if m:
        return float(m.group(1).replace(",", "."))
    n = normaliser(texte)
    if re.search(r"\bdebutant|junior\b", n):
        return 0.0
    return None


def _niveau_etudes(texte: str) -> str:
    n = normaliser(texte)
    for motif, libelle in [
        (r"doctorat|phd|bac ?\+ ?8", "Doctorat"),
        (r"ingenieur|master|bac ?\+ ?5|mastere", "Bac+5 (Master / Ingénieur)"),
        (r"bac ?\+ ?4|maitrise", "Bac+4"),
        (r"licence|bachelor|bac ?\+ ?3", "Bac+3 (Licence)"),
        (r"bts|dut|bac ?\+ ?2", "Bac+2"),
    ]:
        if re.search(motif, n):
            return libelle
    return ""


def analyse_heuristique(titre: str, description: str, competences: str | None, experience: str | None) -> dict:
    lignes_comp = [c for c in re.split(r"[,;\n•]", competences or "") if c.strip()]
    obligatoires = list(lignes_comp)
    souhaitees: list[str] = []
    for ligne in re.split(r"[\n.]", description):
        n = normaliser(ligne)
        if re.search(r"souhait|atout|serait un plus|est un plus|apprecie|nice to have|bonus", n):
            for t in detecter_technologies(ligne):
                souhaitees.append(t)
    technos = detecter_technologies(" ".join([titre, description, competences or ""]))
    souhaitees = [s for s in _dedoublonner(souhaitees) if normaliser(s) not in {normaliser(o) for o in obligatoires}]
    texte_exp = " ".join([experience or "", description])
    annees = _annees(experience or "") if experience else None
    if annees is None:
        annees = _annees(description)
    return {
        "competences_obligatoires": _dedoublonner(obligatoires),
        "competences_souhaitees": souhaitees,
        "technologies": _dedoublonner(technos),
        "experience": {"annees_min": annees, "description": (experience or "").strip()},
        "etudes": {"niveau": _niveau_etudes(texte_exp), "description": ""},
    }


def _normaliser_criteres(brut: dict, repli: dict) -> dict:
    exp = brut.get("experience") if isinstance(brut.get("experience"), dict) else {}
    etu = brut.get("etudes") if isinstance(brut.get("etudes"), dict) else {}
    try:
        annees = float(exp.get("annees_min")) if exp.get("annees_min") is not None else None
    except (TypeError, ValueError):
        annees = None
    return {
        "competences_obligatoires": _dedoublonner(brut.get("competences_obligatoires") or []),
        "competences_souhaitees": _dedoublonner(brut.get("competences_souhaitees") or []),
        "technologies": _dedoublonner(brut.get("technologies") or []),
        "experience": {"annees_min": annees, "description": str(exp.get("description") or "").strip()},
        "etudes": {"niveau": str(etu.get("niveau") or "").strip(), "description": str(etu.get("description") or "").strip()},
    }


def analyser_offre(titre: str, description: str, competences: str | None, experience: str | None) -> tuple[dict, str]:
    repli = analyse_heuristique(titre, description, competences, experience)
    if not llm.llm_disponible():
        return repli, "heuristique"
    try:
        brut = llm.appeler_json(
            SYSTEME,
            PROMPT.format(titre=titre, description=description[:8000], competences=competences or "-", experience=experience or "-"),
            max_tokens=1500,
        )
        if not isinstance(brut, dict):
            raise llm.LLMError("format inattendu")
        return _normaliser_criteres(brut, repli), "llm"
    except llm.LLMError:
        return repli, "heuristique"
