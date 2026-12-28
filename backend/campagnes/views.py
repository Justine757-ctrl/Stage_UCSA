from django.shortcuts import render
from rest_framework import generics, serializers, status
from rest_framework.response import Response

from comptes.permissions import EstResponsable
from .models import Campagne
from .services import RegleMetierException, creer_campagne

# Create your views here.


class CampagneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campagne
        fields = ["id", "libelle", "date_ouverture", "date_cloture", "etat"]
        read_only_fields = ["etat"]


class CampagneListeCreation(generics.ListCreateAPIView):
    """GET : liste des campagnes (tout utilisateur connecté).
    POST : création d'une campagne (responsable des stages uniquement)."""

    queryset = Campagne.objects.all()
    serializer_class = CampagneSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [EstResponsable()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            campagne = creer_campagne(**serializer.validated_data)
        except RegleMetierException as erreur:
            return Response({"detail": str(erreur)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CampagneSerializer(campagne).data, status=status.HTTP_201_CREATED)