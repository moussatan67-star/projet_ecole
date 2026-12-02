from django.urls import path

from . import views

app_name = "teachers"

urlpatterns = [
    path("", views.list_professeur, name="list"),
    path("new/", views.teacher_create, name="new"),
    path("<int:pk>/edit/", views.teacher_update, name="edit"),
    path("<int:pk>/delete/", views.teacher_delete, name="delete"),
]
