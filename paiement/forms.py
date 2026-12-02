from django import forms

from .models import paiement


class PaiementForm(forms.ModelForm):
    """Valide les champs saisis pour un paiement."""

    class Meta:
        model = paiement
        fields = ["eleve_nom", "prix", "mode_paiement", "statut"]
        labels = {
            "eleve_nom": "Nom complet de l'étudiant",
            "prix": "Montant (FCFA)",
            "mode_paiement": "Mode de paiement",
            "statut": "Statut",
        }
        error_messages = {
            "eleve_nom": {
                "required": "Veuillez saisir le nom de l'étudiant.",
            },
            "prix": {
                "required": "Veuillez saisir le montant du paiement.",
                "invalid": "Veuillez saisir un montant valide.",
                "min_value": "Le montant doit être supérieur à zéro.",
            },
            "mode_paiement": {
                "required": "Veuillez choisir un mode de paiement.",
                "invalid_choice": "Veuillez choisir un mode de paiement valide.",
            },
            "statut": {
                "required": "Veuillez choisir le statut du paiement.",
                "invalid_choice": "Veuillez choisir un statut valide.",
            },
        }
        widgets = {
            "eleve_nom": forms.TextInput(attrs={
                "placeholder": "Ex. Awa Diop",
                "autocomplete": "name",
            }),
            "prix": forms.NumberInput(attrs={
                "placeholder": "Ex. 25000",
                "min": "0.01",
                "step": "0.01",
            }),
            "mode_paiement": forms.Select(),
            "statut": forms.Select(),
        }

    def clean_eleve_nom(self):
        """Supprime les espaces superflus autour du nom de l'étudiant."""

        return self.cleaned_data["eleve_nom"].strip()
