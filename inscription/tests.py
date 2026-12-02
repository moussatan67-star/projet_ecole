from django.test import TestCase, override_settings
from django.urls import reverse
from django.core.management import call_command
from django.contrib.auth import get_user_model
from io import StringIO

from cours.models import cour
from paiement.models import paiement
from professeur.models import Teacher

from .models import Etudiant


class InscriptionTests(TestCase):
    def setUp(self):
        self.superuser = get_user_model().objects.create_superuser(
            username="admin-test",
            email="admin@example.com",
            password="Test-password-123",
        )
        self.client.force_login(self.superuser)
        self.form_url = reverse("inscription:inscrire")
        self.etudiant_data = {
            "nom": "Diop",
            "prenom": "Awa",
            "email": "awa@example.com",
            "telephone": "770000000",
            "date_naissance": "2005-04-12",
            "filiere": "Informatique / L1",
        }

    def test_valid_inscription_saves_and_redirects_with_success_message(self):
        response = self.client.post(self.form_url, self.etudiant_data, follow=True)

        self.assertEqual(Etudiant.objects.count(), 1)
        self.assertRedirects(response, reverse("inscription:confirmation"))
        self.assertContains(response, "a bien été enregistrée.")

    def test_invalid_email_and_missing_required_field_are_reported(self):
        data = {**self.etudiant_data, "nom": "", "email": "adresse-invalide"}

        response = self.client.post(self.form_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Etudiant.objects.count(), 0)
        errors = response.context["form"].errors
        self.assertEqual(
            errors["nom"],
            ["Veuillez saisir le nom de l'étudiant."],
        )
        self.assertEqual(
            errors["email"],
            ["Veuillez saisir une adresse e-mail valide."],
        )

    def test_duplicate_email_is_rejected(self):
        Etudiant.objects.create(**self.etudiant_data)

        response = self.client.post(self.form_url, self.etudiant_data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Etudiant.objects.count(), 1)
        self.assertEqual(
            response.context["form"].errors["email"],
            ["Cette adresse e-mail est déjà utilisée."],
        )

    def test_student_list_displays_registered_students(self):
        Etudiant.objects.create(**self.etudiant_data)

        response = self.client.get(reverse("inscription:liste"))

        self.assertContains(response, "Awa Diop")
        self.assertContains(response, "awa@example.com")

    def test_student_detail_displays_database_record(self):
        etudiant = Etudiant.objects.create(**self.etudiant_data)

        response = self.client.get(reverse("students:detail", args=[etudiant.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Awa")
        self.assertContains(response, "Diop")
        self.assertContains(response, "awa@example.com")

    def test_student_list_search_and_filiere_filter_can_be_combined(self):
        Etudiant.objects.create(**self.etudiant_data)
        Etudiant.objects.create(
            **{
                **self.etudiant_data,
                "nom": "Fall",
                "prenom": "Moussa",
                "email": "moussa@example.com",
                "filiere": "Gestion / L2",
            }
        )

        response = self.client.get(
            reverse("inscription:liste"),
            {"q": "Awa", "filiere": "Informatique / L1"},
        )

        self.assertEqual(response.context["total_inscrits"], 2)
        self.assertEqual(response.context["resultats_count"], 1)
        self.assertContains(response, "Awa Diop")
        self.assertNotContains(response, "Moussa Fall")

    def test_student_list_paginates_ten_students_per_page(self):
        for index in range(12):
            Etudiant.objects.create(
                nom=f"Nom {index}",
                prenom=f"Prenom {index}",
                email=f"etudiant{index}@example.com",
                telephone="770000000",
                date_naissance="2005-04-12",
                filiere="Informatique / L1",
            )

        response = self.client.get(reverse("inscription:liste"), {"page": 2})

        self.assertEqual(response.context["total_inscrits"], 12)
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertEqual(len(response.context["etudiants"]), 2)

    def test_student_management_routes_and_phone_validation(self):
        create_url = reverse("students:new")
        self.assertEqual(create_url, "/students/new/")

        invalid_data = {**self.etudiant_data, "telephone": "7612345"}
        response = self.client.post(create_url, invalid_data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Etudiant.objects.count(), 0)
        self.assertIn("Saisir 9 chiffres.", str(response.context["form"].errors))

        response = self.client.post(create_url, self.etudiant_data, follow=True)
        etudiant = Etudiant.objects.get()
        self.assertContains(response, "Étudiant inscrit avec succès")
        self.assertContains(response, "Modifier")
        self.assertEqual(
            reverse("students:edit", args=[etudiant.pk]),
            f"/students/{etudiant.pk}/edit/",
        )

    def test_student_edit_not_found_and_delete_confirmation(self):
        edit_response = self.client.get(reverse("students:edit", args=[999]))
        delete_response = self.client.get(reverse("students:delete", args=[999]))
        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)

        etudiant = Etudiant.objects.create(**self.etudiant_data)
        edit_url = reverse("students:edit", args=[etudiant.pk])
        response = self.client.get(edit_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="Awa"')

        updated_data = {**self.etudiant_data, "nom": "Sow"}
        response = self.client.post(edit_url, updated_data, follow=True)
        self.assertContains(response, "Fiche modifiée")
        etudiant.refresh_from_db()
        self.assertEqual(etudiant.nom, "Sow")

        delete_url = reverse("students:delete", args=[etudiant.pk])
        response = self.client.get(delete_url)
        self.assertContains(response, "Voulez-vous vraiment supprimer Awa Sow")
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertTrue(Etudiant.objects.filter(pk=etudiant.pk).exists())

        response = self.client.post(delete_url, follow=True)
        self.assertFalse(Etudiant.objects.filter(pk=etudiant.pk).exists())
        self.assertContains(response, "Étudiant supprimé")

    def test_normalized_nine_digit_phone_number_is_accepted(self):
        data = {**self.etudiant_data, "telephone": "77 000 00 00"}

        response = self.client.post(reverse("students:new"), data)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Etudiant.objects.get().telephone, "770000000")


class DemoDataCommandTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="demo-admin",
            email="demo-admin@example.com",
            password="Test-password-123",
        )
        self.client.force_login(self.user)

    def test_seed_command_creates_linked_data_and_is_idempotent(self):
        call_command("seed_demo_data", stdout=StringIO())
        call_command("seed_demo_data", stdout=StringIO())

        self.assertEqual(Etudiant.objects.count(), 400)
        self.assertEqual(Teacher.objects.count(), 25)
        self.assertEqual(cour.objects.count(), 25)
        self.assertEqual(paiement.objects.count(), 400)
        self.assertEqual(cour.objects.filter(enseignant__isnull=False).count(), 25)
        self.assertEqual(paiement.objects.filter(etudiant__isnull=False).count(), 400)
        self.assertEqual(
            Etudiant.objects.exclude(nationalite="").values("nationalite").distinct().count(),
            10,
        )

        dashboard = self.client.get(reverse("eleves:home"))
        self.assertEqual(dashboard.context["total_eleves"], 400)
        self.assertEqual(dashboard.context["total_internationaux"], 400)
        self.assertContains(dashboard, "France")


@override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
class SiteAccessTests(TestCase):
    def test_custom_not_found_page_is_rendered(self):
        response = self.client.get("/page-inconnue/")

        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
        self.assertContains(response, "Cette page est introuvable", status_code=404)

    def test_admin_requires_authentication(self):
        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("admin:login")))

    def test_legacy_student_admin_urls_redirect_to_unified_model(self):
        response = self.client.get("/admin/eleves/eleves/add/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response["Location"],
            reverse("admin:inscription_etudiant_add"),
        )

        response = self.client.get("/admin/eleves/eleves/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response["Location"],
            reverse("admin:inscription_etudiant_changelist"),
        )
