from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from comptes.permissions import EstResponsable
from .models import Campagne, EtatCampagne, HistoriqueCampagne
from .services import RegleMetierException, changer_etat, creer_campagne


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


class ChangementEtatSerializer(serializers.Serializer):
    etat = serializers.ChoiceField(choices=EtatCampagne.choices)
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class HistoriqueSerializer(serializers.ModelSerializer):
    auteur = serializers.CharField(source="auteur.username")

    class Meta:
        model = HistoriqueCampagne
        fields = ["id", "auteur", "date", "ancien_etat", "nouvel_etat", "motif"]


class CampagneChangementEtat(APIView):
    """POST : planifier, ouvrir, fermer ou archiver (responsable uniquement)."""

    permission_classes = [EstResponsable]

    def post(self, request, pk):
        get_object_or_404(Campagne, pk=pk)
        serializer = ChangementEtatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            campagne = changer_etat(
                pk, serializer.validated_data["etat"], request.user,
                serializer.validated_data["motif"],
            )
        except RegleMetierException as erreur:
            return Response({"detail": str(erreur)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(CampagneSerializer(campagne).data)


class CampagneHistorique(generics.ListAPIView):
    """GET : historique des changements d'état (responsable uniquement)."""

    permission_classes = [EstResponsable]
    serializer_class = HistoriqueSerializer

    def get_queryset(self):
        campagne = get_object_or_404(Campagne, pk=self.kwargs["pk"])
        return campagne.historique.select_related("auteur")
