"""Fonctions qui transforment les objets de la base en réponses d'API."""
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Candidature, JobOffer, Matching

NIVEAUX = ("forte", "moyenne", "faible")


def niveau_effectif(m: Matching) -> str:
    return m.appreciation or m.niveau


def matching_resume(m: Matching | None) -> dict | None:
    if m is None:
        return None
    return {
        "score_global": m.score_global,
        "niveau": m.niveau,
        "niveau_effectif": niveau_effectif(m),
        "appreciation": m.appreciation,
        "obsolete": m.obsolete,
    }


def matching_detail(m: Matching | None) -> dict | None:
    if m is None:
        return None
    return {**matching_resume(m), "scores": m.scores, "evaluations": m.evaluations,
            "resume": m.resume, "mode": m.mode, "created_at": m.created_at}


def candidature_liste(c: Candidature) -> dict:
    return {
        "id": c.id, "offre_id": c.offre_id, "nom": c.nom, "email": c.email, "nom_fichier": c.nom_fichier,
        "decision": c.decision, "annees_experience": (c.profil or {}).get("annees_experience"),
        "mode_extraction": c.mode_extraction, "created_at": c.created_at, "matching": matching_resume(c.matching),
    }


def candidature_detail(c: Candidature) -> dict:
    return {**candidature_liste(c), "telephone": c.telephone, "profil": c.profil or {},
            "note_recruteur": c.note_recruteur, "offre_titre": c.offre.titre, "matching": matching_detail(c.matching)}


def repartition(candidatures: list[Candidature]) -> dict[str, int]:
    res = {"forte": 0, "moyenne": 0, "faible": 0, "non_analyse": 0}
    for c in candidatures:
        res[niveau_effectif(c.matching) if c.matching else "non_analyse"] += 1
    return res


def offres_avec_candidatures(db: Session, recruteur_id: int) -> list[JobOffer]:
    requete = (
        select(JobOffer)
        .where(JobOffer.recruteur_id == recruteur_id)
        .options(selectinload(JobOffer.candidatures).selectinload(Candidature.matching))
        .order_by(JobOffer.created_at.desc())
    )
    return list(db.scalars(requete).all())


def offre_out(offre: JobOffer) -> dict:
    return {
        "id": offre.id, "titre": offre.titre, "description": offre.description, "competences": offre.competences,
        "experience": offre.experience, "recruteur_id": offre.recruteur_id, "created_at": offre.created_at,
        "criteres": offre.criteres, "criteres_valides": offre.criteres_valides, "criteres_mode": offre.criteres_mode,
        "nb_candidatures": len(offre.candidatures), "repartition": repartition(offre.candidatures),
    }
