"""renommer DateMaj en dateMaj

Revision ID: 395bbbd9be12
Revises: 9c133b9fb516
Create Date: 2026-11-27 02:16:00.042036

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '395bbbd9be12'
down_revision: Union[str, Sequence[str], None] = '9c133b9fb516'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Renommage (et non suppression + ajout) pour conserver les données existantes
    op.alter_column("tache", "DateMaj", new_column_name="dateMaj")


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("tache", "dateMaj", new_column_name="DateMaj")
