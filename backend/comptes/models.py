from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    ETUDIANT = "ETUDIANT", "Étudiant"
    RESPONSABLE = "RESPONSABLE", "Responsable des stages"
    ENTREPRISE = "ENTREPRISE", "Représentant d'entreprise"
    TUTEUR = "TUTEUR", "Tuteur en entreprise"
    ENCADREUR = "ENCADREUR", "Encadreur académique"
    ADMIN = "ADMIN", "Administrateur système"


class Utilisateur(AbstractUser):
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.ETUDIANT)
    matricule = models.CharField(max_length=20, unique=True, null=True, blank=True)  # RG01

    def __str__(self):
        return f"{self.username} ({self.role})"