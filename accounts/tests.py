from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from inscription.models import Etudiant
from professeur.models import Teacher


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="enseignant",
            password="Test-password-123",
        )

    def test_login_rejects_incorrect_password(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "enseignant", "password": "wrong"},
        )
        self.assertContains(response, "Identifiants incorrects.")

    def test_login_and_logout(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "enseignant", "password": "Test-password-123"},
        )
        self.assertRedirects(response, reverse("eleves:home"))

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))

        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)

    def test_anonymous_student_list_redirects_to_login(self):
        response = self.client.get(reverse("students:list"))
        self.assertRedirects(
            response,
            f'{reverse("accounts:login")}?next={reverse("students:list")}',
        )


class StudentPermissionTests(TestCase):
    def setUp(self):
        call_command("setup_roles")
        consultation = Group.objects.get(name="CONSULTATION")
        enseignant = Group.objects.get(name="ENSEIGNANTS")
        direction = Group.objects.get(name="DIRECTION")

        self.consultation = get_user_model().objects.create_user(
            username="consultation",
            password="Test-password-123",
        )
        self.consultation.groups.add(consultation)
        self.enseignant = get_user_model().objects.create_user(
            username="enseignant",
            password="Test-password-123",
        )
        self.enseignant.groups.add(enseignant)
        self.direction = get_user_model().objects.create_user(
            username="direction",
            password="Test-password-123",
        )
        self.direction.groups.add(direction)

        self.student = Etudiant.objects.create(
            nom="Diop",
            prenom="Awa",
            email="awa@example.com",
            telephone="770000000",
            date_naissance="2005-04-12",
            filiere="Informatique / L1",
        )
        self.teacher = Teacher.objects.create(
            nom="Sow",
            prenom="Mariam",
            email="mariam@example.com",
            telephone="770000000",
            matiere="Mathématiques",
        )

    def test_consultation_can_view_but_not_create(self):
        self.client.force_login(self.consultation)
        self.assertEqual(
            self.client.get(reverse("students:list")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("students:new")).status_code,
            403,
        )

    def test_teacher_can_create_and_edit_but_not_delete(self):
        self.client.force_login(self.enseignant)
        self.assertEqual(
            self.client.get(reverse("students:new")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("students:edit", args=[self.student.pk])
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("students:delete", args=[self.student.pk])
            ).status_code,
            403,
        )

    def test_direction_can_delete(self):
        self.client.force_login(self.direction)
        self.assertEqual(
            self.client.get(
                reverse("students:delete", args=[self.student.pk])
            ).status_code,
            200,
        )

    def test_consultation_can_view_teachers_but_not_create_them(self):
        self.client.force_login(self.consultation)
        self.assertEqual(
            self.client.get(reverse("teachers:list")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("teachers:new")).status_code,
            403,
        )

    def test_consultation_can_view_legacy_teacher_model_in_admin(self):
        self.consultation.is_staff = True
        self.consultation.save(update_fields=("is_staff",))
        self.client.force_login(self.consultation)
        self.assertEqual(
            self.client.get(
                reverse("admin:professeur_professeur_changelist")
            ).status_code,
            200,
        )

    def test_setup_roles_command_is_idempotent(self):
        call_command("setup_roles")
        consultation = Group.objects.get(name="CONSULTATION")
        permissions = set(
            consultation.permissions.values_list(
                "content_type__app_label",
                "codename",
            )
        )
        self.assertIn(("professeur", "view_teacher"), permissions)
        self.assertIn(("professeur", "view_professeur"), permissions)
        self.assertIn(("inscription", "view_etudiant"), permissions)
        self.assertEqual(Group.objects.count(), 3)
