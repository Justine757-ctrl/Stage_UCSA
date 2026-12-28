from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class Role(models.TextChoices):
    ETUDIANT = "ETUDIANT", "Étudiant"
    RESPONSABLE = "RESPONSABLE", "Responsable des stages"
    ENTREPRISE = "ENTREPRISE", "Représentant d'entreprise"
    TUTEUR = "TUTEUR", "Tuteur en entreprise"
    ENCADREUR = "ENCADREUR", "Encadreur académique"
    ADMIN = "ADMIN", "Administrateur système"


class UtilisateurManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        # Sans cela, le superutilisateur recevrait le rôle par défaut : Étudiant
        extra_fields.setdefault("role", Role.ADMIN)
        return super().create_superuser(username, email, password, **extra_fields)


class Utilisateur(AbstractUser):
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.ETUDIANT)
    matricule = models.CharField(max_length=20, unique=True, null=True, blank=True)  # RG01

    objects = UtilisateurManager()

    def __str__(self):
        return f"{self.username} ({self.role})"
