from django.db import models
from django.db.models import F, Q
# Create your models here.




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

    def __str__(self):
        return f"{self.libelle} ({self.etat})"