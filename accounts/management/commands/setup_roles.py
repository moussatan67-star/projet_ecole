from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


ROLE_PERMISSIONS = {
    "CONSULTATION": (
        "inscription.view_etudiant",
        "professeur.view_teacher",
        "professeur.view_professeur",
    ),
    "ENSEIGNANTS": (
        "inscription.view_etudiant",
        "inscription.add_etudiant",
        "inscription.change_etudiant",
        "professeur.view_teacher",
        "professeur.view_professeur",
    ),
    "DIRECTION": (
        "inscription.view_etudiant",
        "inscription.add_etudiant",
        "inscription.change_etudiant",
        "inscription.delete_etudiant",
        "professeur.view_teacher",
        "professeur.view_professeur",
    ),
}


class Command(BaseCommand):
    help = "Crée les groupes scolaires et configure leurs permissions."

    @transaction.atomic
    def handle(self, *args, **options):
        for group_name, permission_names in ROLE_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            for permission_name in permission_names:
                app_label, codename = permission_name.split(".", maxsplit=1)
                try:
                    permission = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=codename,
                    )
                except Permission.DoesNotExist as error:
                    raise CommandError(
                        f"Permission « {permission_name} » introuvable. "
                        "Exécutez d’abord les migrations."
                    ) from error
                group.permissions.add(permission)

        self.stdout.write(
            self.style.SUCCESS("Groupes et permissions configurés.")
        )
