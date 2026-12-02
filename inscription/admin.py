from django.contrib import admin

from .models import Etudiant


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "prenom",
        "nationalite",
        "email",
        "telephone",
        "date_naissance",
        "age",
        "filiere",
        "date_inscription",
    )
    list_filter = ("nationalite", "filiere", "date_inscription")
    search_fields = ("nom", "prenom", "email", "telephone")
    ordering = ("-date_inscription",)
