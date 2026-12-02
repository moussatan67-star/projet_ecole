"""
URL configuration for projet_ecole project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView


urlpatterns = [
    path(
        "admin/eleves/eleves/add/",
        RedirectView.as_view(
            pattern_name="admin:inscription_etudiant_add",
            permanent=False,
        ),
    ),
    path(
        "admin/eleves/eleves/",
        RedirectView.as_view(
            pattern_name="admin:inscription_etudiant_changelist",
            permanent=False,
        ),
    ),
    path("admin/", admin.site.urls),
    path("", include("eleves.urls")),
    path("cours/", include("cours.urls")),
    path("absence/", include("absence.urls")),
    path("paiement/", include("paiement.urls")),
    path("professeur/", include("professeur.urls")),
    path("inscription/", include("inscription.urls")),
    path("accounts/", include("accounts.urls")),
    path(
        "students/",
        include(("inscription.student_urls", "students"), namespace="students"),
    ),
    path(
        "teachers/",
        include(("professeur.teacher_urls", "teachers"), namespace="teachers"),
    ),
]