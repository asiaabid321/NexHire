from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import config
from app.deps import get_db, get_current_user
from app.models import User
from app.services import llm
from app.services.sorties import candidature_liste, offres_avec_candidatures, repartition

router = APIRouter(tags=["Tableau de bord"])


@router.get("/statut")
def statut():
    """Indique si un LLM est configuré (sinon l'application fonctionne en mode heuristique)."""
    return {**llm.info_llm(), "embeddings": config.EMBEDDING_BACKEND}


@router.get("/dashboard")
def tableau_de_bord(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offres = offres_avec_candidatures(db, user.id)
    candidatures = [c for o in offres for c in o.candidatures]
    decisions = {"a_examiner": 0, "a_contacter": 0, "non_retenue": 0}
    for c in candidatures:
        decisions[c.decision] = decisions.get(c.decision, 0) + 1
    titres = {o.id: o.titre for o in offres}
    recents = sorted(candidatures, key=lambda c: c.created_at, reverse=True)[:6]
    return {
        "nb_offres": len(offres),
        "nb_candidatures": len(candidatures),
        "niveaux": repartition(candidatures),
        "decisions": decisions,
        "offres": [
            {"id": o.id, "titre": o.titre, "created_at": o.created_at, "criteres_valides": o.criteres_valides,
             "nb_candidatures": len(o.candidatures), "repartition": repartition(o.candidatures)}
            for o in offres
        ],
        "recents": [{**candidature_liste(c), "offre_titre": titres[c.offre_id]} for c in recents],
    }
