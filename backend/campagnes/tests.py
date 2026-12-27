from datetime import date, timedelta
from unittest.mock import Mock

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from campagnes.models import Campagne, EtatCampagne
from campagnes.services import RegleMetierException, creer_campagne, verifier_transition
from comptes.models import Role, Utilisateur

URL = "/api/campagnes/"
VALIDE = {"libelle": "Campagne 2027", "date_ouverture": "2027-01-15", "date_cloture": "2027-03-01"}


# ---------- Tests unitaires du service, sans base de données ----------

def test_refuse_cloture_avant_ouverture():
    # CA03.1 : étant donné une clôture antérieure à l'ouverture
    depot = Mock()
    # quand on crée la campagne, alors une erreur est levée
    with pytest.raises(RegleMetierException):
        creer_campagne("Campagne 2027", date(2027, 3, 1), date(2027, 1, 15), depot=depot)
    # et rien n'est enregistré
    depot.create.assert_not_called()


def test_refuse_cloture_egale_ouverture():
    # RG03 : la clôture doit être strictement après l'ouverture
    depot = Mock()
    with pytest.raises(RegleMetierException):
        creer_campagne("Campagne 2027", date(2027, 1, 15), date(2027, 1, 15), depot=depot)
    depot.create.assert_not_called()


def test_cree_campagne_valide():
    # Cas nominal : des dates cohérentes -> la campagne est enregistrée
    depot = Mock()
    creer_campagne("Campagne 2027", date(2027, 1, 15), date(2027, 3, 1), depot=depot)
    depot.create.assert_called_once()


def test_campagne_fermee_n_est_pas_ouverte():
    # CA03.2 (partiel) : une campagne Fermée n'accepte pas de candidatures
    campagne = Campagne(libelle="X", date_ouverture=date(2027, 1, 15),
                        date_cloture=date(2027, 3, 1), etat=EtatCampagne.FERMEE)
    assert campagne.est_ouverte() is False


# ---------- Tests de l'API, avec la base de test ----------

@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def responsable(db):
    return Utilisateur.objects.create_user("resp@ucsa.tg", password="Test-2026!", role=Role.RESPONSABLE)


@pytest.fixture
def etudiant(db):
    return Utilisateur.objects.create_user("etu@ucsa.tg", password="Test-2026!", role=Role.ETUDIANT)


def test_responsable_cree_une_campagne(client, responsable):
    client.force_authenticate(responsable)
    r = client.post(URL, VALIDE, format="json")
    assert r.status_code == 201
    assert r.data["etat"] == EtatCampagne.BROUILLON
    assert Campagne.objects.count() == 1


def test_api_refuse_cloture_avant_ouverture(client, responsable):
    # CA03.1 via l'API : refus 400 et rien en base
    client.force_authenticate(responsable)
    donnees = {**VALIDE, "date_ouverture": "2027-03-01", "date_cloture": "2027-01-15"}
    r = client.post(URL, donnees, format="json")
    assert r.status_code == 400
    assert "RG03" in r.data["detail"]
    assert Campagne.objects.count() == 0


def test_etudiant_ne_peut_pas_creer_campagne(client, etudiant):
    # Droits (ENF02) : seul le responsable crée une campagne
    client.force_authenticate(etudiant)
    r = client.post(URL, VALIDE, format="json")
    assert r.status_code == 403
    assert Campagne.objects.count() == 0


def test_creation_refusee_sans_connexion(client, db):
    r = client.post(URL, VALIDE, format="json")
    assert r.status_code == 401


# ---------- Cycle de vie (US03), RG04 et RG21 ----------

def _campagne(etat):
    return Campagne(libelle="X", date_ouverture=date(2027, 1, 15),
                    date_cloture=date(2027, 3, 1), etat=etat)


@pytest.mark.parametrize("ancien, nouveau", [
    ("BROUILLON", "PLANIFIEE"), ("PLANIFIEE", "OUVERTE"),
    ("OUVERTE", "FERMEE"), ("FERMEE", "ARCHIVEE"),
])
def test_transitions_autorisees(ancien, nouveau):
    verifier_transition(_campagne(ancien), nouveau, jour=date(2027, 1, 20))


@pytest.mark.parametrize("ancien, nouveau", [
    ("BROUILLON", "OUVERTE"), ("FERMEE", "OUVERTE"),
    ("OUVERTE", "BROUILLON"), ("ARCHIVEE", "FERMEE"), ("OUVERTE", "OUVERTE"),
])
def test_transitions_interdites(ancien, nouveau):
    with pytest.raises(RegleMetierException):
        verifier_transition(_campagne(ancien), nouveau, jour=date(2027, 1, 20))


def test_ouverture_refusee_apres_la_date_de_cloture():
    with pytest.raises(RegleMetierException):
        verifier_transition(_campagne("PLANIFIEE"), "OUVERTE", jour=date(2027, 3, 2))


@pytest.mark.parametrize("etat, jour, attendu", [
    ("OUVERTE", date(2027, 1, 14), False),
    ("OUVERTE", date(2027, 1, 15), True),
    ("OUVERTE", date(2027, 3, 1), True),
    ("OUVERTE", date(2027, 3, 2), False),
    ("FERMEE", date(2027, 1, 20), False),
])
def test_periode_de_candidature(etat, jour, attendu):
    # RG04
    assert _campagne(etat).accepte_candidatures(jour) is attendu


@pytest.fixture
def campagne(db):
    aujourd_hui = timezone.localdate()
    return Campagne.objects.create(libelle="Campagne", date_ouverture=aujourd_hui,
                                   date_cloture=aujourd_hui + timedelta(days=30))


def test_responsable_planifie_ouvre_et_ferme_avec_historique(client, responsable, campagne):
    client.force_authenticate(responsable)
    for etat in ("PLANIFIEE", "OUVERTE", "FERMEE"):
        r = client.post(f"{URL}{campagne.pk}/etat/", {"etat": etat, "motif": "Test"}, format="json")
        assert r.status_code == 200
        assert r.data["etat"] == etat
    lignes = client.get(f"{URL}{campagne.pk}/historique/").data
    assert [(x["ancien_etat"], x["nouvel_etat"]) for x in lignes] == [
        ("BROUILLON", "PLANIFIEE"), ("PLANIFIEE", "OUVERTE"), ("OUVERTE", "FERMEE")]
    assert lignes[0]["auteur"] == "resp@ucsa.tg"
    assert lignes[0]["motif"] == "Test"
    assert lignes[0]["date"]


def test_transition_interdite_ne_change_rien(client, responsable, campagne):
    client.force_authenticate(responsable)
    r = client.post(f"{URL}{campagne.pk}/etat/", {"etat": "FERMEE"}, format="json")
    assert r.status_code == 400
    campagne.refresh_from_db()
    assert campagne.etat == EtatCampagne.BROUILLON
    assert campagne.historique.count() == 0


def test_etudiant_ne_change_pas_l_etat(client, etudiant, campagne):
    client.force_authenticate(etudiant)
    assert client.post(f"{URL}{campagne.pk}/etat/", {"etat": "PLANIFIEE"}, format="json").status_code == 403
    assert client.get(f"{URL}{campagne.pk}/historique/").status_code == 403
