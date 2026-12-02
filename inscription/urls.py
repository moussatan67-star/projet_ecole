from django.urls import path

from . import views

app_name = "inscription"

urlpatterns = [
    path("", views.inscrire_etudiant, name="inscrire"),
    path("confirmation/", views.confirmation, name="confirmation"),
    path("etudiants/", views.liste_etudiants, name="liste"),
]
