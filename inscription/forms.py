from django import forms

from .models import Etudiant


class StudentForm(forms.ModelForm):
    """Valide et enregistre les informations saisies pour un étudiant."""

    def __init__(self, *args, **kwargs):
        """Rend obligatoires les données attendues lors d'une inscription."""

        super().__init__(*args, **kwargs)
        for field_name in ("email", "telephone", "date_naissance", "filiere"):
            self.fields[field_name].required = True

    class Meta:
        model = Etudiant
        fields = [
            "nom",
            "prenom",
            "nationalite",
            "email",
            "telephone",
            "date_naissance",
            "filiere",
        ]
        labels = {
            "nom": "Nom",
            "prenom": "Prénom",
            "nationalite": "Nationalité",
            "email": "Adresse e-mail",
            "telephone": "Téléphone",
            "date_naissance": "Date de naissance",
            "filiere": "Filière / classe",
        }
        error_messages = {
            "nom": {"required": "Veuillez saisir le nom de l'étudiant."},
            "prenom": {"required": "Veuillez saisir le prénom de l'étudiant."},
            "email": {
                "required": "Veuillez saisir une adresse e-mail.",
                "invalid": "Veuillez saisir une adresse e-mail valide.",
                "unique": "Cette adresse e-mail est déjà utilisée.",
            },
            "telephone": {"required": "Veuillez saisir un numéro de téléphone."},
            "date_naissance": {
                "required": "Veuillez saisir la date de naissance."
            },
            "filiere": {"required": "Veuillez saisir la filière ou la classe."},
        }
        widgets = {
            "nom": forms.TextInput(attrs={
                "autocomplete": "family-name",
                "placeholder": "Ex. Diop",
            }),
            "prenom": forms.TextInput(attrs={
                "autocomplete": "given-name",
                "placeholder": "Ex. Awa",
            }),
            "nationalite": forms.TextInput(attrs={
                "autocomplete": "country-name",
                "placeholder": "Ex. France",
            }),
            "email": forms.EmailInput(attrs={
                "autocomplete": "email",
                "placeholder": "Ex. awa@example.com",
            }),
            "telephone": forms.TextInput(attrs={
                "autocomplete": "tel",
                "placeholder": "Ex. 77 000 00 00",
            }),
            "date_naissance": forms.DateInput(attrs={
                "type": "date",
            }),
            "filiere": forms.TextInput(attrs={
                "placeholder": "Ex. Informatique / L1",
            }),
        }

    def clean_nom(self):
        """Supprime les espaces superflus autour du nom."""

        return self.cleaned_data["nom"].strip()

    def clean_prenom(self):
        """Supprime les espaces superflus autour du prénom."""

        return self.cleaned_data["prenom"].strip()

    def clean_telephone(self):
        """Normalise puis valide le numéro de téléphone."""

        telephone = self.cleaned_data["telephone"].replace(" ", "").strip()
        if telephone and (
            not telephone.isascii()
            or not telephone.isdigit()
            or len(telephone) != 9
        ):
            raise forms.ValidationError("Saisir 9 chiffres.")
        return telephone

    def clean_filiere(self):
        """Supprime les espaces superflus autour de la filière."""

        return self.cleaned_data["filiere"].strip()


EtudiantForm = StudentForm
