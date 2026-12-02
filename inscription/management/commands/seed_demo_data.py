from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cours.models import cour
from paiement.models import paiement
from professeur.models import Teacher

from ...models import Etudiant


STUDENT_FIRST_NAMES = (
    "Alex", "Amira", "Arjun", "Camila", "Chen", "David", "Elena", "Emma",
    "Fatima", "Hana", "Hugo", "Isabella", "Jin", "Luca", "Maya", "Noah",
    "Oliver", "Priya", "Sofia", "Yuki",
)
STUDENT_LAST_NAMES = (
    "Anderson", "Bernard", "Chen", "Costa", "Dubois", "Garcia", "Haddad",
    "Ivanov", "Kim", "Kumar", "Laurent", "Martin", "Moreau", "Muller",
    "Nakamura", "Rossi", "Silva", "Singh", "Smith", "Tanaka",
)
TEACHER_FIRST_NAMES = (
    "Amina", "Carlos", "Chloe", "Daniel", "Elif", "Felix", "Grace", "Hassan",
    "Iris", "Javier", "Kai", "Leila", "Marco", "Nadia", "Oscar", "Pavel",
    "Quinn", "Ravi", "Sara", "Tom", "Uma", "Victor", "Wen", "Yara", "Zoe",
)
TEACHER_LAST_NAMES = (
    "Adams", "Bauer", "Chen", "Duarte", "Evans", "Fischer", "Garcia",
    "Hassan", "Ito", "Jones", "Khan", "Lopez", "Meyer", "Novak", "Olsen",
    "Patel", "Quinn", "Reyes", "Sato", "Taylor", "Ueda", "Vega", "Wang",
    "Xu", "Young",
)
SUBJECTS = (
    "Mathématiques", "Physique", "Chimie", "Informatique", "Biologie",
    "Économie", "Gestion", "Comptabilité", "Droit", "Anglais",
    "Français", "Espagnol", "Histoire", "Géographie", "Statistiques",
    "Réseaux", "Cybersécurité", "Intelligence artificielle", "Marketing",
    "Finance", "Sociologie", "Communication", "Électronique", "Mécanique",
    "Énergie",
)
INTERNATIONAL_COUNTRIES = (
    ("+33", "France"),
    ("+34", "Espagne"),
    ("+49", "Allemagne"),
    ("+44", "Royaume-Uni"),
    ("+1", "États-Unis"),
    ("+39", "Italie"),
    ("+31", "Pays-Bas"),
    ("+32", "Belgique"),
    ("+212", "Maroc"),
    ("+225", "Côte d'Ivoire"),
)


def demo_phone(index):
    dial_code = INTERNATIONAL_COUNTRIES[(index - 1) % len(INTERNATIONAL_COUNTRIES)][0]
    return f"{dial_code} 6{index:08d}"


def demo_nationality(index):
    return INTERNATIONAL_COUNTRIES[(index - 1) % len(INTERNATIONAL_COUNTRIES)][1]


class Command(BaseCommand):
    help = "Ajoute des étudiants, enseignants, cours et paiements de démonstration."

    @transaction.atomic
    def handle(self, *args, **options):
        created_students = 0
        students = []

        for index in range(1, 401):
            first_name = STUDENT_FIRST_NAMES[(index - 1) // len(STUDENT_LAST_NAMES)]
            last_name = STUDENT_LAST_NAMES[(index - 1) % len(STUDENT_LAST_NAMES)]
            email = f"demo.international.student.{index:03d}@example.test"
            student, created = Etudiant.objects.get_or_create(
                email=email,
                defaults={
                    "nom": last_name,
                    "prenom": first_name,
                    "nationalite": demo_nationality(index),
                    "telephone": demo_phone(index),
                    "date_naissance": date(
                        1990 + index % 15,
                        (index - 1) % 12 + 1,
                        (index - 1) % 28 + 1,
                    ),
                    "filiere": f"Programme international - {SUBJECTS[(index - 1) % len(SUBJECTS)]}",
                },
            )
            if student.nationalite != demo_nationality(index):
                student.nationalite = demo_nationality(index)
                student.save(update_fields=["nationalite"])
            created_students += int(created)
            students.append(student)

        created_teachers = 0
        created_courses = 0
        schedules = [choice[0] for choice in cour.DEROULEMENT]

        for index, subject in enumerate(SUBJECTS, start=1):
            email = f"demo.international.teacher.{index:02d}@example.test"
            teacher, created = Teacher.objects.get_or_create(
                email=email,
                defaults={
                    "nom": TEACHER_LAST_NAMES[index - 1],
                    "prenom": TEACHER_FIRST_NAMES[index - 1],
                    "telephone": demo_phone(1000 + index),
                    "matiere": subject,
                },
            )
            created_teachers += int(created)

            course_name = f"Programme international - {subject}"
            course, course_created = cour.objects.get_or_create(
                nom=course_name,
                defaults={
                    "heur_deroulement": schedules[(index - 1) % len(schedules)],
                    "enseignant": teacher,
                },
            )
            if course.enseignant_id not in (None, teacher.pk):
                raise CommandError(
                    f"Le cours « {course_name} » est déjà attribué à un autre enseignant."
                )
            if course.enseignant_id is None:
                course.enseignant = teacher
                course.save(update_fields=["enseignant"])
            created_courses += int(course_created)

        created_payments = 0
        payment_methods = [choice[0] for choice in paiement.MODE_CHOICES]
        for index, student in enumerate(students, start=1):
            _, created = paiement.objects.get_or_create(
                etudiant=student,
                eleve_nom=str(student),
                defaults={
                    "prix": Decimal(25000 + (index % 8) * 5000),
                    "mode_paiement": payment_methods[(index - 1) % len(payment_methods)],
                    "statut": "en_attente" if index % 5 == 0 else "paye",
                },
            )
            created_payments += int(created)

        self.stdout.write(
            self.style.SUCCESS(
                "Données de démonstration prêtes : "
                f"{created_students} étudiants, "
                f"{created_teachers} enseignants, "
                f"{created_courses} cours et "
                f"{created_payments} paiements créés."
            )
        )
