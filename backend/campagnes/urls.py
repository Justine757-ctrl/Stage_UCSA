from django.urls import path

from .views import CampagneChangementEtat, CampagneHistorique, CampagneListeCreation

urlpatterns = [
    path("campagnes/", CampagneListeCreation.as_view(), name="campagnes"),
    path("campagnes/<int:pk>/etat/", CampagneChangementEtat.as_view(), name="campagne-etat"),
    path("campagnes/<int:pk>/historique/", CampagneHistorique.as_view(), name="campagne-historique"),
]
