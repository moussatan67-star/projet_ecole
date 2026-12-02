from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from cours.models import cour
from inscription.models import Etudiant
from paiement.models import paiement
from professeur.models import Teacher

class ElevesViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="eleves-admin",
            email="eleves-admin@example.com",
            password="Test-password-123",
        )
        self.client.force_login(self.user)
        self.etudiant = Etudiant.objects.create(
            nom="Diop",
            prenom="Awa",
            nationalite="France",
            telephone="+33 6 12 34 56 78",
            date_naissance=date(2005, 4, 12),
            age=20,
            email="awa@example.com",
            filiere="Informatique",
        )

    def test_home_displays_students_from_database(self):
        teacher = Teacher.objects.create(
            nom="Martin",
            prenom="Alex",
            email="alex.teacher@example.com",
            telephone="+33 6 12 34 56 79",
            matiere="Informatique",
        )
        cour.objects.create(
            nom="Informatique",
            heur_deroulement=cour.DEROULEMENT[0][0],
            enseignant=teacher,
        )
        paiement.objects.create(
            eleve_nom="Awa Diop",
            etudiant=self.etudiant,
            prix=Decimal("25000"),
            mode_paiement="wave",
        )

        response = self.client.get(reverse("eleves:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Diop")
        self.assertContains(response, "Awa")
        self.assertContains(response, "awa@example.com")
        self.assertContains(response, "France")
        self.assertContains(response, reverse("students:detail", args=[self.etudiant.pk]))
        self.assertEqual(response.context["total_eleves"], 1)
        self.assertEqual(response.context["total_internationaux"], 1)
        self.assertEqual(response.context["total_enseignants"], 1)
        self.assertEqual(response.context["total_cours"], 1)
        self.assertEqual(response.context["total_paiements"], 1)

    def test_detail_displays_all_student_information(self):
        response = self.client.get(
            reverse("students:detail", args=[self.etudiant.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Diop")
        self.assertContains(response, "Awa")
        self.assertContains(response, "20 ans")
        self.assertContains(response, "awa@example.com")

    def test_legacy_detail_route_redirects_to_student_detail(self):
        response = self.client.get(reverse("eleves:detail", args=[self.etudiant.pk]))

        self.assertRedirects(
            response,
            reverse("students:detail", args=[self.etudiant.pk]),
        )

    def test_detail_returns_404_for_unknown_student(self):
        response = self.client.get(reverse("students:detail", args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_home_handles_empty_database(self):
        self.etudiant.delete()

        response = self.client.get(reverse("eleves:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aucun")
        self.assertEqual(response.context["total_eleves"], 0)
