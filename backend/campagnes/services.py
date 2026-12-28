from .models import Campagne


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