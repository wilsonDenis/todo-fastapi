"""noms snake_case et etat contraint

Revision ID: e2b5072e2513
Revises: 268de283625d
Create Date: 2026-11-28 03:01:50.641091

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e2b5072e2513'
down_revision: Union[str, Sequence[str], None] = '268de283625d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Colonnes renommées : (ancien nom, nouveau nom)
RENOMMAGES = [
    ("dateEch", "date_fin"),
    ("dateCre", "date_creation"),
    ("dateMaj", "date_maj"),
]

# Valeurs de l'état : (ancienne valeur, nouvelle valeur)
ETATS = [
    ("A faire", "aFaire"),
    ("En Cours", "enCours"),
    ("Terminee", "terminee"),
]


def upgrade() -> None:
    """Upgrade schema."""
    # 1. Renommer (et non supprimer + recréer) pour conserver les données
    for ancien, nouveau in RENOMMAGES:
        op.alter_column("tache", ancien, new_column_name=nouveau)

    # 2. Convertir les états déjà enregistrés vers les nouvelles valeurs
    for ancien, nouveau in ETATS:
        op.execute(sa.text("UPDATE tache SET etat = :n WHERE etat = :a").bindparams(n=nouveau, a=ancien))

    # 3. Limiter la longueur des textes et n'autoriser que les états connus
    op.alter_column("tache", "titre", type_=sa.String(100), existing_type=sa.String(), existing_nullable=False)
    op.alter_column("tache", "etat", type_=sa.String(20), existing_type=sa.String(), existing_nullable=False)
    op.create_check_constraint(
        "etat_tache", "tache", "etat IN ('aFaire', 'enCours', 'terminee')"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("etat_tache", "tache", type_="check")
    op.alter_column("tache", "etat", type_=sa.String(), existing_type=sa.String(20), existing_nullable=False)
    op.alter_column("tache", "titre", type_=sa.String(), existing_type=sa.String(100), existing_nullable=False)

    for ancien, nouveau in ETATS:
        op.execute(sa.text("UPDATE tache SET etat = :a WHERE etat = :n").bindparams(n=nouveau, a=ancien))

    for ancien, nouveau in RENOMMAGES:
        op.alter_column("tache", nouveau, new_column_name=ancien)
