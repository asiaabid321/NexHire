"""Test de bout en bout : inscription -> offre -> critères IA -> import CV -> matching -> décision.

Lancer :  pytest -q      (utilise SQLite et le mode heuristique : aucune clé API nécessaire)
"""
import os
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

import pytest
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

RACINE = Path(__file__).resolve().parent.parent
TMP = tempfile.mkdtemp()
os.environ.update(
    DATABASE_URL=f"sqlite:///{TMP}/test.db", SECRET_KEY="cle-de-test", LLM_API_KEY="", UPLOAD_DIR=f"{TMP}/uploads"
)
sys.path.insert(0, str(RACINE))
subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=RACINE, env=os.environ, check=True, capture_output=True)

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def faire_pdf(lignes: list[str]) -> bytes:
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    y = 800
    for l in lignes:
        c.drawString(50, y, l)
        y -= 18
    c.save()
    return buf.getvalue()


CV_FORT = [
    "Sarra Ben Ali", "sarra.benali@mail.com | +216 22 333 444", "",
    "PROFIL", "Développeuse backend passionnée par les API et les données.", "",
    "EXPÉRIENCE PROFESSIONNELLE",
    "Développeuse Python - Société Alpha 03/2020 - 09/2024",
    "Création d'API REST avec FastAPI et PostgreSQL, déploiement avec Docker.",
    "Stage développeur - Beta 06/2019 - 09/2019", "",
    "FORMATION", "Master en Informatique - ISIMM Monastir 2018 - 2020",
    "Licence en Informatique 2015 - 2018", "",
    "COMPÉTENCES", "Langages : Python, SQL, JavaScript", "Outils : Docker, Git, FastAPI, PostgreSQL",
]
CV_MOYEN = [
    "Omar Trabelsi", "omar.t@mail.com", "",
    "EXPÉRIENCE", "Développeur web junior - Gamma 2023 - 2024",
    "Développement de sites avec Python et Django.", "",
    "FORMATION", "Licence en Informatique 2019 - 2022", "",
    "COMPÉTENCES", "Python, Django, HTML, CSS, Git",
]
CV_FAIBLE = [
    "Lina Gharbi", "lina.g@mail.com", "",
    "EXPÉRIENCE", "Graphiste freelance - Studio Delta 2022 - 2024", "Création de logos et affiches.", "",
    "FORMATION", "BTS Communication visuelle 2020 - 2022", "",
    "COMPÉTENCES", "Photoshop, Illustrator, Figma",
]


def test_parcours_complet():
    # --- inscription / connexion
    r = client.post("/auth/register", json={"nom": "Asia Abid", "email": "Asia@Test.com", "mot_de_passe": "motdepasse1", "entreprise": "ISIMM"})
    assert r.status_code == 201
    assert client.post("/auth/register", json={"nom": "X Y", "email": "asia@test.com", "mot_de_passe": "motdepasse1"}).status_code == 400
    assert client.post("/auth/login", data={"username": "asia@test.com", "password": "faux"}).status_code == 401
    token = client.post("/auth/login", data={"username": "asia@test.com", "password": "motdepasse1"}).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    assert client.get("/offres").status_code == 401
    assert client.put("/auth/me", json={"nom": "Asia A.", "entreprise": "LTIM"}, headers=h).json()["entreprise"] == "LTIM"

    # --- offre + analyse IA des critères
    offre = client.post("/offres", headers=h, json={
        "titre": "Développeur Backend Python",
        "description": "Nous recherchons un développeur pour concevoir des API avec Python et FastAPI sur PostgreSQL. "
                       "La maîtrise de Docker serait un plus. Profil Bac+5 (Master ou ingénieur).",
        "competences": "Python, FastAPI, PostgreSQL", "experience": "3 ans minimum"}).json()
    oid = offre["id"]
    assert offre["criteres"] is None
    a = client.post(f"/offres/{oid}/analyser", headers=h).json()
    assert a["criteres_valides"] is False and a["criteres_mode"] == "heuristique"
    assert "Python" in a["criteres"]["competences_obligatoires"]
    assert a["criteres"]["experience"]["annees_min"] == 3
    assert a["criteres"]["etudes"]["niveau"].startswith("Bac+5")
    assert "Docker" in a["criteres"]["competences_souhaitees"]

    # le matching est refusé tant que les critères ne sont pas validés
    cv_ids = []
    for nom, lignes in [("fort.pdf", CV_FORT), ("moyen.pdf", CV_MOYEN), ("faible.pdf", CV_FAIBLE)]:
        r = client.post(f"/offres/{oid}/candidatures", headers=h, files={"fichier": (nom, faire_pdf(lignes), "application/pdf")})
        assert r.status_code == 201, r.text
        cv_ids.append(r.json()["id"])
    assert client.post(f"/candidatures/{cv_ids[0]}/matching", headers=h).status_code == 409

    v = client.put(f"/offres/{oid}/criteres", headers=h, json=a["criteres"]).json()
    assert v["criteres_valides"] is True

    # --- import : contrôles
    assert client.post(f"/offres/{oid}/candidatures", headers=h, files={"fichier": ("x.pdf", b"pas un pdf", "application/pdf")}).status_code == 422

    # --- extraction du CV fort
    d = client.get(f"/candidatures/{cv_ids[0]}", headers=h).json()
    assert d["nom"] == "Sarra Ben Ali" and d["email"] == "sarra.benali@mail.com"
    assert d["profil"]["annees_experience"] >= 4.5   # le stage n'est pas compté
    assert "Docker" in d["profil"]["technologies"]

    # --- matching RAG + LangGraph
    res = {}
    for cid in cv_ids:
        r = client.post(f"/candidatures/{cid}/matching", headers=h)
        assert r.status_code == 200, r.text
        res[cid] = r.json()["matching"]
    fort, moyen, faible = (res[i] for i in cv_ids)
    assert fort["niveau"] == "forte" and fort["score_global"] >= 75
    assert faible["niveau"] == "faible"
    assert fort["score_global"] > moyen["score_global"] > faible["score_global"]
    preuves = [p for e in fort["evaluations"] for p in e["preuves"]]
    assert preuves and all(p["verifiee"] for p in preuves)       # preuves réellement présentes dans le CV
    assert all(e["preuves"] == [] for e in faible["evaluations"] if e["statut"] == "non_satisfait" and e["categorie"].startswith(("competence", "techno")))

    for e in moyen["evaluations"]:
        print(e["categorie"], "|", e["critere"], "|", e["statut"], "|", e["justification"])
    print(moyen["scores"], moyen["resume"])

    # --- validation humaine
    r = client.put(f"/candidatures/{cv_ids[0]}/decision", headers=h, json={"decision": "a_contacter", "note_recruteur": "Bon profil"})
    assert r.json()["decision"] == "a_contacter" and r.json()["note_recruteur"] == "Bon profil"
    r = client.put(f"/candidatures/{cv_ids[1]}/appreciation", headers=h, json={"appreciation": "forte"}).json()
    assert r["matching"]["niveau_effectif"] == "forte" and r["matching"]["niveau"] != "forte"
    assert client.get(f"/candidatures/{cv_ids[0]}/fichier", headers=h).headers["content-type"] == "application/pdf"

    # --- tableau de bord
    t = client.get("/dashboard", headers=h).json()
    assert t["nb_offres"] == 1 and t["nb_candidatures"] == 3 and t["decisions"]["a_contacter"] == 1
    assert t["niveaux"]["non_analyse"] == 0

    # --- changer les critères rend les résultats obsolètes
    c2 = dict(a["criteres"], technologies=a["criteres"]["technologies"] + ["Kubernetes"])
    client.put(f"/offres/{oid}/criteres", headers=h, json=c2)
    assert client.get(f"/candidatures/{cv_ids[0]}", headers=h).json()["matching"]["obsolete"] is True

    # --- isolation entre recruteurs
    client.post("/auth/register", json={"nom": "Autre Rh", "email": "autre@test.com", "mot_de_passe": "motdepasse2"})
    h2 = {"Authorization": "Bearer " + client.post("/auth/login", data={"username": "autre@test.com", "password": "motdepasse2"}).json()["access_token"]}
    assert client.get(f"/offres/{oid}", headers=h2).status_code == 404
    assert client.get(f"/candidatures/{cv_ids[0]}", headers=h2).status_code == 404
    assert client.get(f"/candidatures/{cv_ids[0]}/fichier", headers=h2).status_code == 404

    # --- suppression
    assert client.delete(f"/candidatures/{cv_ids[2]}", headers=h).status_code == 204
    assert client.delete(f"/offres/{oid}", headers=h).status_code == 204
    assert client.get("/offres", headers=h).json() == []
