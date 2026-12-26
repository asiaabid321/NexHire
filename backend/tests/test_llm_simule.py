"""Teste le chemin « LLM » sans appeler de vrai fournisseur : la réponse HTTP est simulée."""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "cle-de-test")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config  # noqa: E402
from app.services import cv_parser, llm, matching_graph, offer_analyzer  # noqa: E402

CV = """Sarra Ben Ali
sarra@mail.com
EXPÉRIENCE
Développeuse Python - Alpha 03/2020 - 09/2024
Création d'API REST avec FastAPI et PostgreSQL.
FORMATION
Master en Informatique 2018 - 2020
COMPÉTENCES
Python, SQL, Docker"""


def faux_fournisseur(monkeypatch, reponses):
    monkeypatch.setattr(config, "LLM_API_KEY", "sk-ant-" + "x" * 30)
    monkeypatch.setattr(config, "LLM_PROVIDER", "")
    monkeypatch.setattr(llm, "_requete", lambda fournisseur, systeme, user, max_tokens: json.dumps(reponses(systeme, user)))


def test_chemin_llm(monkeypatch):
    def reponses(systeme, user):
        if "structures des CV" in systeme:
            return {"nom": "Sarra Ben Ali", "email": "sarra@mail.com", "telephone": "", "resume": "Dev backend.",
                    "formation": [{"diplome": "Master en Informatique", "etablissement": "ISIMM", "annee": "2020"}],
                    "experience": [{"poste": "Développeuse Python", "entreprise": "Alpha", "periode": "03/2020 - 09/2024", "description": ""}],
                    "competences": ["Python"], "technologies": ["Python", "FastAPI"], "annees_experience": 4.5}
        if "critères de sélection" in systeme:
            return {"competences_obligatoires": ["Python", "Kubernetes", "Python"], "competences_souhaitees": [], "technologies": ["FastAPI"],
                    "experience": {"annees_min": "3", "description": "3 ans"}, "etudes": {"niveau": "Bac+5", "description": ""}}
        return {"evaluations": [
            {"id": "c1", "statut": "satisfait", "preuves": ["Développeuse Python - Alpha"], "justification": "Python utilisé."},
            {"id": "c2", "statut": "satisfait", "preuves": ["Expert Kubernetes certifié en production"], "justification": "Inventé."},
            {"id": "c3", "statut": "satisfait", "preuves": ["Création d'API REST avec FastAPI et PostgreSQL."], "justification": "OK."},
        ]}

    faux_fournisseur(monkeypatch, reponses)
    assert llm.info_llm()["fournisseur"] == "anthropic"

    criteres, mode = offer_analyzer.analyser_offre("Dev", "Offre Python", None, None)
    assert mode == "llm" and criteres["competences_obligatoires"] == ["Python", "Kubernetes"]
    assert criteres["experience"]["annees_min"] == 3.0

    profil, mode = cv_parser.extraire_profil(CV)
    assert mode == "llm" and profil["annees_experience"] == 4.5

    sans_exp = {**criteres, "experience": {"annees_min": None, "description": ""}, "etudes": {"niveau": "", "description": ""}}
    res = matching_graph.lancer_matching(CV, profil, sans_exp)
    ev = {e["critere"]: e for e in res["evaluations"]}
    assert res["mode"] == "llm"
    assert ev["Python"]["statut"] == "satisfait" and ev["Python"]["preuves"][0]["verifiee"]
    # la preuve inventée est détectée : la compétence est rétrogradée et signalée
    assert ev["Kubernetes"]["statut"] == "partiel" and not ev["Kubernetes"]["preuves"][0]["verifiee"]
    assert ev["FastAPI"]["statut"] == "satisfait"


def test_repli_si_llm_en_erreur(monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "sk-ant-" + "x" * 30)

    def casse(*a, **k):
        raise llm.LLMError("panne")

    monkeypatch.setattr(llm, "appeler_json", casse)
    profil, mode = cv_parser.extraire_profil(CV)
    assert mode == "heuristique" and profil["email"] == "sarra@mail.com"
