from django.shortcuts import render


def list_absence(request):
    """Affiche la page de suivi des absences."""

    return render(request, "absence/list_absence.html")
