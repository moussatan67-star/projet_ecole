from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TeacherForm
from .models import Teacher


@login_required
@permission_required("professeur.view_teacher", raise_exception=True)
def list_professeur(request):
    """Affiche les enseignants enregistrés."""

    return render(
        request,
        "professeur/list_proffesseur.html",
        {"liste_professeurs": Teacher.objects.all()},
    )


@login_required
@permission_required("professeur.add_teacher", raise_exception=True)
def teacher_create(request):
    """Affiche et traite le formulaire de création d'un enseignant."""

    if request.method == "POST":
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Enseignant ajouté avec succès")
            return redirect("teachers:new")
    else:
        form = TeacherForm()

    return render(request, "professeur/teacher_form.html", {"form": form})


@login_required
@permission_required("professeur.change_teacher", raise_exception=True)
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, "Enseignant modifié avec succès")
            return redirect("teachers:list")
    else:
        form = TeacherForm(instance=teacher)
    return render(
        request,
        "professeur/teacher_form.html",
        {"form": form, "is_edit": True, "teacher": teacher},
    )


@login_required
@permission_required("professeur.delete_teacher", raise_exception=True)
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == "POST":
        teacher.delete()
        messages.success(request, "Enseignant supprimé")
        return redirect("teachers:list")
    return render(
        request,
        "professeur/teacher_confirm_delete.html",
        {"teacher": teacher},
    )
