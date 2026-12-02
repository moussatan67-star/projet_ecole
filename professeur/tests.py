from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Teacher


class TeacherFormTests(TestCase):
    def setUp(self):
        self.superuser = get_user_model().objects.create_superuser(
            username="admin-test",
            email="admin@example.com",
            password="Test-password-123",
        )
        self.client.force_login(self.superuser)
        self.url = reverse("teachers:new")
        self.data = {
            "nom": "Ndiaye",
            "prenom": "Fatou",
            "email": "fatou@isepat.edu.sn",
            "telephone": "771234567",
            "matiere": "Mathématiques",
        }

    def test_teacher_can_be_added_and_success_message_is_shown(self):
        response = self.client.post(self.url, self.data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 1)
        self.assertContains(response, "Enseignant ajouté avec succès")

    def test_teacher_phone_validation_rejects_invalid_number(self):
        response = self.client.post(
            self.url,
            {**self.data, "telephone": "7612345"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 0)
        self.assertIn(
            "Saisir 9 chiffres.",
            str(response.context["form"].errors),
        )

    def test_teacher_email_must_use_isepat_domain(self):
        response = self.client.post(
            self.url,
            {**self.data, "email": "fatou@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 0)
        self.assertIn(
            "@isepat.edu.sn",
            str(response.context["form"].errors),
        )

    def test_teacher_list_displays_database_records(self):
        Teacher.objects.create(**self.data)

        response = self.client.get(reverse("teachers:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fatou")
        self.assertContains(response, "fatou@isepat.edu.sn")
        self.assertContains(response, "Mathématiques")
