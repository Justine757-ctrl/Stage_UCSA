from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class MoiView(APIView):
    """Renvoie l'utilisateur connecté et son rôle."""

    def get(self, request):
        u = request.user
        return Response({"id": u.id, "username": u.username, "role": u.role})


class DeconnexionView(APIView):
    """Invalide le jeton de rafraîchissement (CA01.3)."""

    def post(self, request):
        refresh = request.data.get("refresh")
        # RefreshToken(None) créerait un nouveau jeton au lieu d'échouer
        if not isinstance(refresh, str) or not refresh:
            return Response(
                {"detail": "Le jeton de rafraîchissement est obligatoire."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            jeton = RefreshToken(refresh)
        except TokenError:
            return Response({"detail": "Jeton invalide"}, status=status.HTTP_400_BAD_REQUEST)
        # On ne peut terminer que sa propre session
        if str(jeton.get("user_id")) != str(request.user.pk):
            return Response({"detail": "Jeton invalide"}, status=status.HTTP_400_BAD_REQUEST)
        jeton.blacklist()
        return Response(status=status.HTTP_205_RESET_CONTENT)
