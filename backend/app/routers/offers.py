from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import User, JobOffer
from app.schemas import OffreCreate, OffreUpdate, OffreOut, Criteres
from app.services.offer_analyzer import analyser_offre
from app.services.sorties import offre_out, offres_avec_candidatures

router = APIRouter(prefix="/offres", tags=["Offres d'emploi"])


def trouver_offre(offre_id: int, db: Session, user: User) -> JobOffer:
    offre = db.get(JobOffer, offre_id)
    # on renvoie 404 aussi si l'offre appartient à un autre recruteur
    if offre is None or offre.recruteur_id != user.id:
        raise HTTPException(status_code=404, detail="Offre introuvable")
    return offre


@router.post("", response_model=OffreOut, status_code=201)
def creer_offre(data: OffreCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offre = JobOffer(**data.model_dump(), recruteur_id=user.id)
    db.add(offre)
    db.commit()
    db.refresh(offre)
    return offre_out(offre)


@router.get("", response_model=list[OffreOut])
def lister_offres(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [offre_out(o) for o in offres_avec_candidatures(db, user.id)]


@router.get("/{offre_id}", response_model=OffreOut)
def voir_offre(offre_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return offre_out(trouver_offre(offre_id, db, user))


@router.put("/{offre_id}", response_model=OffreOut)
def modifier_offre(offre_id: int, data: OffreUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offre = trouver_offre(offre_id, db, user)
    for champ, valeur in data.model_dump().items():
        setattr(offre, champ, valeur)
    db.commit()
    db.refresh(offre)
    return offre_out(offre)


@router.delete("/{offre_id}", status_code=204)
def supprimer_offre(offre_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offre = trouver_offre(offre_id, db, user)
    fichiers = [Path(c.chemin_fichier) for c in offre.candidatures]
    db.delete(offre)
    db.commit()
    for f in fichiers:
        f.unlink(missing_ok=True)


@router.post("/{offre_id}/analyser", response_model=OffreOut)
def analyser(offre_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """L'IA extrait les critères de l'offre. Le recruteur doit ensuite les vérifier et les valider."""
    offre = trouver_offre(offre_id, db, user)
    criteres, mode = analyser_offre(offre.titre, offre.description, offre.competences, offre.experience)
    offre.criteres = criteres
    offre.criteres_mode = mode
    offre.criteres_valides = False
    for c in offre.candidatures:
        if c.matching:
            c.matching.obsolete = True
    db.commit()
    db.refresh(offre)
    return offre_out(offre)


@router.put("/{offre_id}/criteres", response_model=OffreOut)
def valider_criteres(offre_id: int, data: Criteres, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Enregistre les critères relus / modifiés par le recruteur et les marque comme validés."""
    offre = trouver_offre(offre_id, db, user)
    nouveaux = data.model_dump()
    if not (nouveaux["competences_obligatoires"] or nouveaux["competences_souhaitees"] or nouveaux["technologies"]
            or nouveaux["experience"]["annees_min"] is not None or nouveaux["experience"]["description"]
            or nouveaux["etudes"]["niveau"] or nouveaux["etudes"]["description"]):
        raise HTTPException(status_code=422, detail="Ajoutez au moins un critère avant de valider")
    if nouveaux != offre.criteres:
        for c in offre.candidatures:
            if c.matching:
                c.matching.obsolete = True
    offre.criteres = nouveaux
    offre.criteres_valides = True
    if offre.criteres_mode is None:
        offre.criteres_mode = "manuel"
    db.commit()
    db.refresh(offre)
    return offre_out(offre)
