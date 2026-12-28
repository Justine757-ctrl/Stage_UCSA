from django.contrib import admin

from .models import Campagne


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display = ("libelle", "date_ouverture", "date_cloture", "etat")
    list_filter = ("etat",)