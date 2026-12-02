from django import forms

from .models import Teacher


class TeacherForm(forms.ModelForm):
    """Valide les informations saisies pour un enseignant."""

    class Meta:
        model = Teacher
        fields = ["nom", "prenom", "email", "telephone", "matiere"]
        labels = {
            "nom": "Nom",
            "prenom": "Prénom",
            "email": "Adresse e-mail",
            "telephone": "Téléphone",
            "matiere": "Matière enseignée",
        }
        widgets = {
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "telephone": forms.TextInput(
                attrs={"autocomplete": "tel", "placeholder": "Ex. 77 000 00 00"}
            ),
            "matiere": forms.TextInput(),
        }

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

    def clean_email(self):
        """Limite les adresses professionnelles au domaine ISEP-AT."""

        email = self.cleaned_data["email"].strip().lower()
        if not email.endswith("@isepat.edu.sn"):
            raise forms.ValidationError(
                "Utiliser une adresse se terminant par @isepat.edu.sn."
            )
        return email
