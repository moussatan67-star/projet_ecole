from django.db import models


class cour(models.Model):
    """Représente un cours proposé par l'établissement."""

    DEROULEMENT = (
        ("a l'instant", "a l'instant"),
        ("apres midi", "apres midi"),
        ("soire", "soire"),
    )
    nom = models.CharField(max_length=100)
    heur_deroulement = models.CharField(max_length=100, choices=DEROULEMENT)
    enseignant = models.ForeignKey(
        "professeur.Teacher",
        on_delete=models.SET_NULL,
        related_name="cours",
        null=True,
        blank=True,
    )

    def __str__(self):
        """Retourne le nom du cours."""

        return self.nom