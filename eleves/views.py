from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cours.models import cour
from inscription.models import Etudiant
from paiement.models import paiement
from professeur.models import Teacher


def eleves_detail(request, id):
    """Redirige l'ancienne URL vers la fiche étudiant unifiée."""

    get_object_or_404(Etudiant, pk=id)
    return redirect("students:detail", pk=id)


@login_required
def home(request):
    """Affiche les indicateurs et les dernières fiches étudiantes."""

    etudiants = Etudiant.objects.order_by("-date_inscription", "-pk")
    nationalites = Etudiant.objects.values_list("nationalite", flat=True)
    nationalites_senegalaises = {
        "",
        "senegal",
        "sénégal",
        "senegalaise",
        "sénégalaise",
        "senegalais",
        "sénégalais",
        "senegalese",
    }
    total_internationaux = sum(
        nationalite.strip().casefold() not in nationalites_senegalaises
        for nationalite in nationalites
    )
    context = {
        "eleves": etudiants[:10],
        "total_eleves": etudiants.count(),
        "total_internationaux": total_internationaux,
        "total_enseignants": Teacher.objects.count(),
        "total_cours": cour.objects.count(),
        "total_paiements": paiement.objects.count(),
    }
    return render(request, "eleves/acceuil.html", context)