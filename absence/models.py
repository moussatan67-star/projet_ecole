from django.db import models


class Absence(models.Model):
    """Enregistre une absence associée à un cours."""

    heur_absence = models.DateTimeField(auto_now=True)
    cours_absenter = models.CharField(max_length=50)

    def __str__(self):
        """Retourne le cours associé à l'absence."""

        return self.cours_absenter
