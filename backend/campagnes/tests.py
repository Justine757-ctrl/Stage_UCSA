from datetime import date
from unittest.mock import Mock

import pytest
from rest_framework.test import APIClient

from campagnes.models import Campagne, EtatCampagne
from campagnes.services import RegleMetierException, creer_campagne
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