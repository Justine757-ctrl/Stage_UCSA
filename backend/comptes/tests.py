import pytest
from django.core.management import CommandError, call_command
from rest_framework.test import APIClient

from campagnes.models import Campagne
from comptes.models import Role, Utilisateur

URL_CONNEXION = "/api/auth/connexion/"
URL_MOI = "/api/auth/moi/"
URL_RAFRAICHIR = "/api/auth/rafraichir/"
URL_DECONNEXION = "/api/auth/deconnexion/"
MDP = "Test-2026!"


@pytest.fixture
def responsable(db):
    return Utilisateur.objects.create_user("resp@ucsa.tg", password=MDP, role=Role.RESPONSABLE)


@pytest.fixture
def client():
    return APIClient()


def se_connecter(client, username, password):
    return client.post(URL_CONNEXION, {"username": username, "password": password}, format="json")


def test_mot_de_passe_stocke_hache(responsable):
    # ENF01 : jamais de mot de passe en clair
    assert responsable.password != MDP
    assert responsable.password.startswith("pbkdf2_sha256$")


def test_connexion_compte_actif_renvoie_jeton_et_role(client, responsable):
    # CA01.1 : compte actif + bon mot de passe -> jeton, et accès à son espace avec son rôle
    r = se_connecter(client, "resp@ucsa.tg", MDP)
    assert r.status_code == 200
    assert "access" in r.data and "refresh" in r.data

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")
    moi = client.get(URL_MOI)
    assert moi.status_code == 200
    assert moi.data["role"] == Role.RESPONSABLE


def test_connexion_refusee_mauvais_mot_de_passe(client, responsable):
    # CA01.2 : mauvais mot de passe -> refus, aucun jeton
    r = se_connecter(client, "resp@ucsa.tg", "faux")
    assert r.status_code == 401
    assert "access" not in r.data


def test_connexion_refusee_compte_inactif(client, responsable):
    # CA01.2 : compte inactif -> refus
    responsable.is_active = False
    responsable.save()
    r = se_connecter(client, "resp@ucsa.tg", MDP)
    assert r.status_code == 401


def test_route_protegee_refusee_sans_jeton(client, db):
    # Les routes de l'API sont fermées sans jeton
    assert client.get(URL_MOI).status_code == 401


def test_deconnexion_invalide_le_jeton_de_rafraichissement(client, responsable):
    # CA01.3 : après déconnexion, le jeton de rafraîchissement ne marche plus
    jetons = se_connecter(client, "resp@ucsa.tg", MDP).data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {jetons['access']}")
    r = client.post(URL_DECONNEXION, {"refresh": jetons["refresh"]}, format="json")
    assert r.status_code == 205

    r2 = client.post(URL_RAFRAICHIR, {"refresh": jetons["refresh"]}, format="json")
    assert r2.status_code == 401


def test_deconnexion_ferme_les_routes_protegees(client, responsable):
    # CA-US01.3 : le jeton d'accès est refusé dès la déconnexion
    jetons = se_connecter(client, "resp@ucsa.tg", MDP).data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {jetons['access']}")
    assert client.get(URL_MOI).status_code == 200
    client.post(URL_DECONNEXION, {"refresh": jetons["refresh"]}, format="json")
    assert client.get(URL_MOI).status_code == 401


def test_deconnexion_ferme_aussi_un_jeton_rafraichi(client, responsable):
    jetons = se_connecter(client, "resp@ucsa.tg", MDP).data
    nouveau = client.post(URL_RAFRAICHIR, {"refresh": jetons["refresh"]}, format="json").data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {nouveau['access']}")
    client.post(URL_DECONNEXION, {"refresh": jetons["refresh"]}, format="json")
    assert client.get(URL_MOI).status_code == 401


@pytest.mark.parametrize("donnees", [{}, {"refresh": None}, {"refresh": ""}, {"refresh": "faux"}])
def test_deconnexion_refusee_sans_jeton_valide(client, responsable, donnees):
    jetons = se_connecter(client, "resp@ucsa.tg", MDP).data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {jetons['access']}")
    assert client.post(URL_DECONNEXION, donnees, format="json").status_code == 400
    assert client.get(URL_MOI).status_code == 200


def test_deconnexion_refusee_avec_le_jeton_d_un_autre(client, responsable):
    Utilisateur.objects.create_user("autre@ucsa.tg", password=MDP)
    jetons_autre = se_connecter(client, "autre@ucsa.tg", MDP).data
    jetons = se_connecter(client, "resp@ucsa.tg", MDP).data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {jetons['access']}")
    r = client.post(URL_DECONNEXION, {"refresh": jetons_autre["refresh"]}, format="json")
    assert r.status_code == 400


def test_superutilisateur_a_le_role_administrateur(db):
    assert Utilisateur.objects.create_superuser("root", password=MDP).role == Role.ADMIN


def test_seed_demo_peut_etre_relance(client, db, settings):
    settings.DEBUG = True
    call_command("seed_demo", mot_de_passe=MDP)
    call_command("seed_demo", mot_de_passe=MDP)
    assert Utilisateur.objects.count() == 6
    assert Campagne.objects.get().accepte_candidatures()
    assert se_connecter(client, "etudiant1", MDP).status_code == 200


def test_seed_demo_refuse_hors_developpement(db, settings):
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("seed_demo", mot_de_passe=MDP)
