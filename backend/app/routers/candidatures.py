from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.deps import get_db, get_current_user
from app.models import Candidature, Matching, User
from app.routers.offers import trouver_offre
from app.schemas import AppreciationIn, CandidatureDetail, CandidatureListe, DecisionIn
from app.services.cv_parser import extraire_profil
from app.services.matching_graph import lancer_matching
from app.services.pdf import PDFError, extraire_texte
from app.services.sorties import candidature_detail, candidature_liste

router = APIRouter(tags=["Candidatures"])


def trouver_candidature(candidature_id: int, db: Session, user: User) -> Candidature:
    c = db.get(Candidature, candidature_id)
    if c is None or c.offre.recruteur_id != user.id:
        raise HTTPException(status_code=404, detail="Candidature introuvable")
    return c


@router.post("/offres/{offre_id}/candidatures", response_model=CandidatureListe, status_code=201)
def importer_cv(offre_id: int, fichier: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offre = trouver_offre(offre_id, db, user)
    contenu = fichier.file.read(config.TAILLE_MAX_CV + 1)
    if len(contenu) > config.TAILLE_MAX_CV:
        raise HTTPException(status_code=413, detail="Fichier trop volumineux (10 Mo maximum)")
    try:
        texte = extraire_texte(contenu)
    except PDFError as e:
        raise HTTPException(status_code=422, detail=str(e))

    profil, mode = extraire_profil(texte)
    dossier = config.UPLOAD_DIR / str(offre.id)
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{uuid4().hex}.pdf"
    chemin.write_bytes(contenu)

    c = Candidature(
        offre_id=offre.id, nom_fichier=(fichier.filename or "cv.pdf")[:255], chemin_fichier=str(chemin), texte=texte,
        nom=(profil.get("nom") or "Candidat sans nom")[:150], email=(profil.get("email") or None),
        telephone=(profil.get("telephone") or None), profil=profil, mode_extraction=mode,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return candidature_liste(c)


@router.get("/offres/{offre_id}/candidatures", response_model=list[CandidatureListe])
def lister_candidatures(offre_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offre = trouver_offre(offre_id, db, user)
    return [candidature_liste(c) for c in sorted(offre.candidatures, key=lambda c: c.created_at, reverse=True)]


@router.get("/candidatures/{candidature_id}", response_model=CandidatureDetail)
def voir_candidature(candidature_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return candidature_detail(trouver_candidature(candidature_id, db, user))


@router.get("/candidatures/{candidature_id}/fichier")
def cv_original(candidature_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    c = trouver_candidature(candidature_id, db, user)
    chemin = Path(c.chemin_fichier)
    if not chemin.exists():
        raise HTTPException(status_code=404, detail="Fichier introuvable sur le serveur")
    return FileResponse(chemin, media_type="application/pdf", headers={"Content-Disposition": "inline"})


@router.delete("/candidatures/{candidature_id}", status_code=204)
def supprimer_candidature(candidature_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    c = trouver_candidature(candidature_id, db, user)
    chemin = Path(c.chemin_fichier)
    db.delete(c)
    db.commit()
    chemin.unlink(missing_ok=True)


@router.put("/candidatures/{candidature_id}/decision", response_model=CandidatureDetail)
def decider(candidature_id: int, data: DecisionIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Décision humaine : l'IA ne modifie jamais ce champ."""
    c = trouver_candidature(candidature_id, db, user)
    c.decision = data.decision
    if data.note_recruteur is not None:
        c.note_recruteur = data.note_recruteur.strip() or None
    db.commit()
    db.refresh(c)
    return candidature_detail(c)


@router.put("/candidatures/{candidature_id}/appreciation", response_model=CandidatureDetail)
def modifier_appreciation(candidature_id: int, data: AppreciationIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    c = trouver_candidature(candidature_id, db, user)
    if c.matching is None:
        raise HTTPException(status_code=409, detail="Lancez d'abord l'analyse de cette candidature")
    c.matching.appreciation = data.appreciation
    db.commit()
    db.refresh(c)
    return candidature_detail(c)


@router.post("/candidatures/{candidature_id}/matching", response_model=CandidatureDetail)
def analyser_candidature(candidature_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    c = trouver_candidature(candidature_id, db, user)
    offre = c.offre
    if not offre.criteres or not offre.criteres_valides:
        raise HTTPException(status_code=409, detail="Validez d'abord les critères de l'offre")
    res = lancer_matching(c.texte, c.profil or {}, offre.criteres)
    m = c.matching or Matching(candidature_id=c.id)
    m.score_global, m.niveau, m.scores = res["score_global"], res["niveau"], res["scores"]
    m.evaluations, m.resume, m.mode, m.obsolete = res["evaluations"], res["resume"], res["mode"], False
    db.add(m)
    db.commit()
    db.refresh(c)
    return candidature_detail(c)
