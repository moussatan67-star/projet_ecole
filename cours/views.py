from django.shortcuts import render

from .models import cour


def list_cour(request):
    """Affiche les cours enregistrés avec leur enseignant."""

    cours = cour.objects.select_related("enseignant").all()
    return render(request, "cours/list_cour.html", {"cours": cours})