from django.db import migrations


def merge_legacy_students(apps, schema_editor):
    Student = apps.get_model("inscription", "Etudiant")
    LegacyStudent = apps.get_model("eleves", "eleves")
    database = schema_editor.connection.alias

    for legacy in LegacyStudent.objects.using(database).order_by("pk"):
        values = {
            "nom": legacy.nom,
            "prenom": legacy.prenon,
            "nationalite": "",
            "email": legacy.email or None,
            "telephone": "",
            "date_naissance": None,
            "age": legacy.age,
            "filiere": "",
        }
        if Student.objects.using(database).filter(pk=legacy.pk).exists():
            Student.objects.using(database).create(**values)
        else:
            Student.objects.using(database).create(pk=legacy.pk, **values)


def restore_legacy_students(apps, schema_editor):
    Student = apps.get_model("inscription", "Etudiant")
    LegacyStudent = apps.get_model("eleves", "eleves")
    database = schema_editor.connection.alias

    for student in Student.objects.using(database).filter(age__isnull=False):
        LegacyStudent.objects.using(database).create(
            pk=student.pk,
            nom=student.nom,
            prenon=student.prenom,
            age=student.age,
            email=student.email or "",
        )


class Migration(migrations.Migration):

    dependencies = [
        ("eleves", "0004_eleves_email"),
        ("inscription", "0004_etudiant_age_alter_etudiant_date_naissance_and_more"),
    ]

    operations = [
        migrations.RunPython(merge_legacy_students, restore_legacy_students),
    ]
