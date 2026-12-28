from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from campagnes.models import Campagne, EtatCampagne
from campagnes.services import changer_etat, creer_campagne
from comptes.models import Role, Utilisateur

CAMPAGNE_DEMO = "Campagne de démonstration"


class Command(BaseCommand):
    help = "Crée des données fictives : un responsable, cinq étudiants et une campagne ouverte."

    def add_arguments(self, parser):
        parser.add_argument("--mot-de-passe", required=True,
                            help="Mot de passe temporaire commun aux comptes de démonstration")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo est réservé au développement (DEBUG=True).")

        responsable = self._compte("responsable", Role.RESPONSABLE, options["mot_de_passe"])
        for numero in range(1, 6):
            self._compte(f"etudiant{numero}", Role.ETUDIANT, options["mot_de_passe"],
                         matricule=f"UCSA-2026-{numero:03d}")

        if not Campagne.objects.filter(libelle=CAMPAGNE_DEMO).exists():
            jour = timezone.localdate()
            campagne = creer_campagne(CAMPAGNE_DEMO, jour, jour + timedelta(days=60))
            for etat in (EtatCampagne.PLANIFIEE, EtatCampagne.OUVERTE):
                changer_etat(campagne.pk, etat, responsable, "Données de démonstration")

        self.stdout.write(self.style.SUCCESS(
            "Comptes prêts : responsable, etudiant1 à etudiant5."))

    def _compte(self, username, role, mot_de_passe, **champs):
        compte, _ = Utilisateur.objects.update_or_create(
            username=username, defaults={"role": role, **champs})
        compte.set_password(mot_de_passe)
        compte.save()
        return compte
