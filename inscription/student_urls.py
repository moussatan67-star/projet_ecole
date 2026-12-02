from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("", views.liste_etudiants, name="list"),
    path("new/", views.student_create, name="new"),
    path("<int:pk>/", views.student_detail, name="detail"),
    path("<int:pk>/edit/", views.student_update, name="edit"),
    path("<int:pk>/delete/", views.student_delete, name="delete"),
]
