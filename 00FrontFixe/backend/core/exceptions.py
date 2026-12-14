"""Erreurs métier de l'application.

Elles ne connaissent rien de HTTP : c'est main.py qui les traduit en codes de réponse.
"""


class TitreDejaUtiliseError(Exception):
    """Une tâche porte déjà ce titre."""

    def __init__(self, titre: str) -> None:
        super().__init__(f"Le titre « {titre} » est déjà utilisé")
        self.titre = titre
