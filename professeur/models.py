from django.db import models
from django.utils import timezone

class Teacher(models.Model):
    """Représente un enseignant et sa matière."""

    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    email = models.EmailField(unique=True, verbose_name="Adresse e-mail")
    telephone = models.CharField(max_length=30, verbose_name="Téléphone")
    matiere = models.CharField(max_length=150, verbose_name="Matière")
    date_inscription = models.DateTimeField(
        default=timezone.now,
        editable=False,
        verbose_name="Date d'inscription",
    )

    class Meta:
        ordering = ["-date_inscription"]
        verbose_name = "enseignant"
        verbose_name_plural = "enseignants"

    def __str__(self):
        """Retourne le nom complet de l'enseignant."""

        return f"{self.prenom} {self.nom}"


class professeur(models.Model):
    """Ancien modèle de professeur conservé pour compatibilité."""

    prenon = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    age = models.IntegerField()

    def __str__(self):
        """Retourne le nom du professeur."""

        return self.nom
