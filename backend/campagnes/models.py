from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class EtatCampagne(models.TextChoices):
    BROUILLON = "BROUILLON", "Brouillon"
    PLANIFIEE = "PLANIFIEE", "Planifiée"
    OUVERTE = "OUVERTE", "Ouverte"
    FERMEE = "FERMEE", "Fermée"
    ARCHIVEE = "ARCHIVEE", "Archivée"


class Campagne(models.Model):
    libelle = models.CharField(max_length=150)
    date_ouverture = models.DateField()
    date_cloture = models.DateField()
    etat = models.CharField(max_length=10, choices=EtatCampagne.choices,
                            default=EtatCampagne.BROUILLON)

    class Meta:
        ordering = ["-date_ouverture"]
        constraints = [
            # RG03 aussi dans la base : seconde ligne de défense
            models.CheckConstraint(
                condition=Q(date_cloture__gt=F("date_ouverture")),
                name="rg03_cloture_apres_ouverture",
            ),
        ]

    def est_ouverte(self):
        return self.etat == EtatCampagne.OUVERTE

    def accepte_candidatures(self, jour=None):
        """RG04 : campagne ouverte et jour compris entre les deux dates."""
        jour = jour or timezone.localdate()
        return self.est_ouverte() and self.date_ouverture <= jour <= self.date_cloture

    def __str__(self):
        return f"{self.libelle} ({self.etat})"


class HistoriqueCampagne(models.Model):
    """RG21 : auteur, date, ancien et nouveau statut, motif si nécessaire."""

    campagne = models.ForeignKey(Campagne, on_delete=models.PROTECT, related_name="historique")
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    date = models.DateTimeField(auto_now_add=True)
    ancien_etat = models.CharField(max_length=10, choices=EtatCampagne.choices)
    nouvel_etat = models.CharField(max_length=10, choices=EtatCampagne.choices)
    motif = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["date", "id"]

    def __str__(self):
        return f"{self.campagne_id} : {self.ancien_etat} -> {self.nouvel_etat}"
