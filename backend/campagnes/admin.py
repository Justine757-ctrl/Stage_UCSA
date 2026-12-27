from django.contrib import admin

from .models import Campagne


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display = ("libelle", "date_ouverture", "date_cloture", "etat")
    list_filter = ("etat",)
    # L'état passe par l'API, sinon le changement ne serait pas tracé (RG21)
    readonly_fields = ("etat",)
