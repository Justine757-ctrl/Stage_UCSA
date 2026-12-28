from django.urls import path

from .views import CampagneListeCreation

urlpatterns = [
    path("campagnes/", CampagneListeCreation.as_view(), name="campagnes"),
]
