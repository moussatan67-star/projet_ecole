from django.db import models


class Etudiant(models.Model):
    """Stocke les informations et l'inscription d'un étudiant."""

    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    nationalite = models.CharField(
        max_length=80,
        blank=True,
        default="",
        verbose_name="Nationalité",
    )
    email = models.EmailField(
        unique=True,
        blank=True,
        null=True,
        verbose_name="Adresse e-mail",
    )
    telephone = models.CharField(
        max_length=30,
        blank=True,
        default="",
        verbose_name="Téléphone",
    )
    date_naissance = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date de naissance",
    )
    age = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        verbose_name="Âge",
    )
    filiere = models.CharField(
        max_length=150,
        blank=True,
        default="",
        verbose_name="Filière / classe",
    )
    date_inscription = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'inscription",
    )

    class Meta:
        ordering = ["-date_inscription"]
        verbose_name = "étudiant"
        verbose_name_plural = "étudiants"

    def __str__(self):
        """Retourne le nom complet de l'étudiant."""

        return f"{self.prenom} {self.nom}"
