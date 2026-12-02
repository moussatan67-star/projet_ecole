from django.contrib import admin

from .models import Teacher, professeur


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        "nom",
        "prenom",
        "email",
        "telephone",
        "matiere",
        "date_inscription",
    )
    search_fields = ("nom", "prenom", "email", "telephone")
    list_filter = ("matiere", "date_inscription")
    ordering = ("-date_inscription",)


admin.site.register(professeur)
