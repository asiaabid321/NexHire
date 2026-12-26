from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


# ---------- Utilisateurs ----------
class UserCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    mot_de_passe: str = Field(min_length=8, max_length=72)
    entreprise: str | None = None


class UserUpdate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    entreprise: str | None = None


class PasswordChange(BaseModel):
    ancien: str
    nouveau: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    id: int
    nom: str
    email: EmailStr
    entreprise: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Critères d'une offre ----------
class Experience(BaseModel):
    annees_min: float | None = None
    description: str = ""


class Etudes(BaseModel):
    niveau: str = ""
    description: str = ""


class Criteres(BaseModel):
    competences_obligatoires: list[str] = []
    competences_souhaitees: list[str] = []
    technologies: list[str] = []
    experience: Experience = Experience()
    etudes: Etudes = Etudes()


# ---------- Offres ----------
class OffreBase(BaseModel):
    titre: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=10)
    competences: str | None = None
    experience: str | None = None


class OffreCreate(OffreBase):
    pass


class OffreUpdate(OffreBase):
    pass


class OffreOut(OffreBase):
    id: int
    recruteur_id: int
    created_at: datetime
    criteres: Criteres | None = None
    criteres_valides: bool = False
    criteres_mode: str | None = None
    nb_candidatures: int = 0
    repartition: dict[str, int] = {}

    model_config = {"from_attributes": True}


# ---------- Candidatures ----------
Decision = Literal["a_examiner", "a_contacter", "non_retenue"]
Niveau = Literal["forte", "moyenne", "faible"]


class DecisionIn(BaseModel):
    decision: Decision
    note_recruteur: str | None = None


class AppreciationIn(BaseModel):
    appreciation: Niveau | None = None


class MatchingResume(BaseModel):
    score_global: float
    niveau: str
    niveau_effectif: str
    appreciation: str | None = None
    obsolete: bool = False


class MatchingDetail(MatchingResume):
    scores: dict
    evaluations: list
    resume: str
    mode: str
    created_at: datetime


class CandidatureListe(BaseModel):
    id: int
    offre_id: int
    nom: str
    email: str | None = None
    nom_fichier: str
    decision: str
    annees_experience: float | None = None
    mode_extraction: str
    created_at: datetime
    matching: MatchingResume | None = None


class CandidatureDetail(CandidatureListe):
    telephone: str | None = None
    profil: dict
    note_recruteur: str | None = None
    offre_titre: str
    matching: MatchingDetail | None = None
