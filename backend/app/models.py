from datetime import datetime
from sqlalchemy import String, Text, Integer, Float, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    entreprise: Mapped[str | None] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    offres: Mapped[list["JobOffer"]] = relationship(back_populates="recruteur")


class JobOffer(Base):
    __tablename__ = "job_offers"

    id: Mapped[int] = mapped_column(primary_key=True)
    titre: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    competences: Mapped[str | None] = mapped_column(Text, nullable=True)
    experience: Mapped[str | None] = mapped_column(String(100), nullable=True)
    recruteur_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # critères extraits par l'IA puis vérifiés / modifiés par le recruteur
    criteres: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    criteres_valides: Mapped[bool] = mapped_column(Boolean, default=False)
    criteres_mode: Mapped[str | None] = mapped_column(String(30), nullable=True)

    recruteur: Mapped["User"] = relationship(back_populates="offres")
    candidatures: Mapped[list["Candidature"]] = relationship(
        back_populates="offre", cascade="all, delete-orphan"
    )


class Candidature(Base):
    __tablename__ = "candidatures"

    id: Mapped[int] = mapped_column(primary_key=True)
    offre_id: Mapped[int] = mapped_column(ForeignKey("job_offers.id"), index=True)
    nom_fichier: Mapped[str] = mapped_column(String(255))
    chemin_fichier: Mapped[str] = mapped_column(String(500))
    texte: Mapped[str] = mapped_column(Text)

    nom: Mapped[str] = mapped_column(String(150))
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telephone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    # formation, experience, competences, technologies, annees_experience, resume
    profil: Mapped[dict] = mapped_column(JSON, default=dict)
    mode_extraction: Mapped[str] = mapped_column(String(30), default="heuristique")

    # À examiner / À contacter / Non retenue : décision du recruteur uniquement
    decision: Mapped[str] = mapped_column(String(20), default="a_examiner")
    note_recruteur: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    offre: Mapped["JobOffer"] = relationship(back_populates="candidatures")
    matching: Mapped["Matching | None"] = relationship(
        back_populates="candidature", uselist=False, cascade="all, delete-orphan"
    )


class Matching(Base):
    __tablename__ = "matchings"

    id: Mapped[int] = mapped_column(primary_key=True)
    candidature_id: Mapped[int] = mapped_column(ForeignKey("candidatures.id"), unique=True)
    score_global: Mapped[float] = mapped_column(Float)
    niveau: Mapped[str] = mapped_column(String(20))  # forte / moyenne / faible (calculé)
    appreciation: Mapped[str | None] = mapped_column(String(20), nullable=True)  # choix du recruteur
    scores: Mapped[dict] = mapped_column(JSON, default=dict)
    evaluations: Mapped[list] = mapped_column(JSON, default=list)
    resume: Mapped[str] = mapped_column(Text, default="")
    mode: Mapped[str] = mapped_column(String(30), default="heuristique")
    obsolete: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    candidature: Mapped["Candidature"] = relationship(back_populates="matching")
