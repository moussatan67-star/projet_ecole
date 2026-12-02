from django.core.validators import MinValueValidator
from django.db import models


class paiement(models.Model):
    """Enregistre le montant et le statut d'un paiement étudiant."""

    MODE_CHOICES = [
        ("especes", "Especes"),
        ("carte", "Carte bancaire"),
        ("wave", "Wave / mobile money"),
        ("virement", "Virement bancaire"),
    ]
    STATUT_CHOICES = [
        ("paye", "Paye"),
        ("en_attente", "En attente"),
    ]

    etudiant = models.ForeignKey(
        "inscription.Etudiant",
        on_delete=models.SET_NULL,
        related_name="paiements",
        null=True,
        blank=True,
    )
    eleve_nom = models.CharField(max_length=150)
    prix = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    heure = models.DateTimeField(auto_now_add=True)
    mode_paiement = models.CharField(max_length=20, choices=MODE_CHOICES)
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default="paye",
    )

    class Meta:
        ordering = ["-heure", "-id"]
        verbose_name = "paiement"
        verbose_name_plural = "paiements"

    def __str__(self):
        """Retourne une représentation lisible du paiement."""

        return (
            f"Paiement #{self.pk or 'nouveau'} - "
            f"{self.eleve_nom} - {self.prix} FCFA"
        )
