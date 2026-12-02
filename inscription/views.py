from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EtudiantForm, StudentForm
from .models import Etudiant


@login_required
@permission_required("inscription.add_etudiant", raise_exception=True)
def student_create(request):
    """Affiche et traite le formulaire de création d'un étudiant."""

    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Étudiant inscrit avec succès")
            return redirect("students:list")
    else:
        form = StudentForm()

    return render(
        request,
        "inscription/student_form.html",
        {"form": form, "is_edit": False},
    )


@login_required
@permission_required("inscription.view_etudiant", raise_exception=True)
def student_detail(request, pk):
    """Affiche la fiche détaillée d'un étudiant."""

    etudiant = get_object_or_404(Etudiant, pk=pk)
    return render(request, "inscription/student_detail.html", {"etudiant": etudiant})


@login_required
@permission_required("inscription.change_etudiant", raise_exception=True)
def student_update(request, pk):
    """Affiche et traite le formulaire de modification d'un étudiant."""

    etudiant = get_object_or_404(Etudiant, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=etudiant)
        if form.is_valid():
            form.save()
            messages.success(request, "Fiche modifiée")
            return redirect("students:list")
    else:
        form = StudentForm(instance=etudiant)

    return render(
        request,
        "inscription/student_form.html",
        {"form": form, "is_edit": True},
    )


@login_required
@permission_required("inscription.delete_etudiant", raise_exception=True)
def student_delete(request, pk):
    """Confirme puis supprime un étudiant."""

    etudiant = get_object_or_404(Etudiant, pk=pk)
    if request.method == "POST":
        etudiant.delete()
        messages.success(request, "Étudiant supprimé")
        return redirect("students:list")

    return render(
        request,
        "inscription/student_confirm_delete.html",
        {"etudiant": etudiant},
    )


def inscrire_etudiant(request):
    """Traite le formulaire historique d'inscription."""

    if request.method == "POST":
        form = EtudiantForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "L'inscription de l'étudiant a bien été enregistrée.",
            )
            return redirect("inscription:confirmation")
    else:
        form = EtudiantForm()

    return render(request, "inscription/formulaire.html", {"form": form})


def confirmation(request):
    """Affiche la confirmation d'inscription."""

    return render(request, "inscription/confirmation.html")


@login_required
@permission_required("inscription.view_etudiant", raise_exception=True)
def liste_etudiants(request):
    """Affiche les étudiants avec recherche, filtre et pagination."""

    recherche = request.GET.get("q", "").strip()
    filiere_selectionnee = request.GET.get("filiere", "").strip()
    etudiants = Etudiant.objects.all()

    if recherche:
        etudiants = etudiants.filter(
            Q(nom__icontains=recherche)
            | Q(prenom__icontains=recherche)
            | Q(nationalite__icontains=recherche)
            | Q(email__icontains=recherche)
            | Q(telephone__icontains=recherche)
        )
    if filiere_selectionnee:
        etudiants = etudiants.filter(filiere=filiere_selectionnee)

    query_params = request.GET.copy()
    query_params.pop("page", None)
    page_obj = Paginator(etudiants, 10).get_page(request.GET.get("page"))

    return render(
        request,
        "inscription/liste_etudiants.html",
        {
            "etudiants": page_obj.object_list,
            "page_obj": page_obj,
            "total_inscrits": Etudiant.objects.count(),
            "resultats_count": page_obj.paginator.count,
            "filieres": (
                Etudiant.objects.order_by("filiere")
                .values_list("filiere", flat=True)
                .distinct()
            ),
            "recherche": recherche,
            "filiere_selectionnee": filiere_selectionnee,
            "pagination_query": query_params.urlencode(),
        },
    )
