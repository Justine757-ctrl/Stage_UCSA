from django.db import transaction
from django.utils import timezone

from .models import Campagne, EtatCampagne, HistoriqueCampagne

# Cycle de vie du cahier des charges (6.3) : une étape à la fois, sans retour.
TRANSITIONS = {
    EtatCampagne.BROUILLON: EtatCampagne.PLANIFIEE,
    EtatCampagne.PLANIFIEE: EtatCampagne.OUVERTE,
    EtatCampagne.OUVERTE: EtatCampagne.FERMEE,
    EtatCampagne.FERMEE: EtatCampagne.ARCHIVEE,
}


class RegleMetierException(Exception):
    """Erreur levée quand une règle de gestion n'est pas respectée."""


def creer_campagne(libelle, date_ouverture, date_cloture, depot=None):
    """Crée une campagne en appliquant RG03."""
    if date_cloture <= date_ouverture:
        raise RegleMetierException(
            "La date de clôture doit être postérieure à la date d'ouverture (RG03)."
        )
    depot = depot or Campagne.objects
    return depot.create(
        libelle=libelle, date_ouverture=date_ouverture, date_cloture=date_cloture
    )


def verifier_transition(campagne, nouvel_etat, jour=None):
    """Lève une erreur si la campagne ne peut pas passer à nouvel_etat."""
    if TRANSITIONS.get(campagne.etat) != nouvel_etat:
        raise RegleMetierException(
            f"Transition interdite : {EtatCampagne(campagne.etat).label} "
            f"vers {EtatCampagne(nouvel_etat).label}."
        )
    jour = jour or timezone.localdate()
    if nouvel_etat == EtatCampagne.OUVERTE and campagne.date_cloture < jour:
        raise RegleMetierException(
            "Impossible d'ouvrir une campagne dont la date de clôture est passée (RG04)."
        )


@transaction.atomic
def changer_etat(campagne_id, nouvel_etat, auteur, motif=""):
    """Change l'état et trace l'opération (RG21), les deux ou aucun."""
    campagne = Campagne.objects.select_for_update().get(pk=campagne_id)
    verifier_transition(campagne, nouvel_etat)
    ancien_etat = campagne.etat
    campagne.etat = nouvel_etat
    campagne.save(update_fields=["etat"])
    HistoriqueCampagne.objects.create(
        campagne=campagne, auteur=auteur, ancien_etat=ancien_etat,
        nouvel_etat=nouvel_etat, motif=motif,
    )
    return campagne
