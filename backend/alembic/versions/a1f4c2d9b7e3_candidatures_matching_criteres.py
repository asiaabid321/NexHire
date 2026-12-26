"""candidatures, matchings et criteres des offres

Revision ID: a1f4c2d9b7e3
Revises: 63823f561fe0
Create Date: 2026-12-17 10:00:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "a1f4c2d9b7e3"
down_revision: Union[str, Sequence[str], None] = "63823f561fe0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("job_offers", sa.Column("criteres", sa.JSON(), nullable=True))
    op.add_column("job_offers", sa.Column("criteres_valides", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("job_offers", sa.Column("criteres_mode", sa.String(length=30), nullable=True))

    op.create_table(
        "candidatures",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("offre_id", sa.Integer(), nullable=False),
        sa.Column("nom_fichier", sa.String(length=255), nullable=False),
        sa.Column("chemin_fichier", sa.String(length=500), nullable=False),
        sa.Column("texte", sa.Text(), nullable=False),
        sa.Column("nom", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("telephone", sa.String(length=50), nullable=True),
        sa.Column("profil", sa.JSON(), nullable=False),
        sa.Column("mode_extraction", sa.String(length=30), nullable=False),
        sa.Column("decision", sa.String(length=20), nullable=False),
        sa.Column("note_recruteur", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["offre_id"], ["job_offers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_candidatures_offre_id"), "candidatures", ["offre_id"], unique=False)

    op.create_table(
        "matchings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("candidature_id", sa.Integer(), nullable=False),
        sa.Column("score_global", sa.Float(), nullable=False),
        sa.Column("niveau", sa.String(length=20), nullable=False),
        sa.Column("appreciation", sa.String(length=20), nullable=True),
        sa.Column("scores", sa.JSON(), nullable=False),
        sa.Column("evaluations", sa.JSON(), nullable=False),
        sa.Column("resume", sa.Text(), nullable=False),
        sa.Column("mode", sa.String(length=30), nullable=False),
        sa.Column("obsolete", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["candidature_id"], ["candidatures.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("candidature_id"),
    )


def downgrade() -> None:
    op.drop_table("matchings")
    op.drop_index(op.f("ix_candidatures_offre_id"), table_name="candidatures")
    op.drop_table("candidatures")
    op.drop_column("job_offers", "criteres_mode")
    op.drop_column("job_offers", "criteres_valides")
    op.drop_column("job_offers", "criteres")
