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
        try:
            RefreshToken(request.data.get("refresh")).blacklist()
        except (TokenError, TypeError):
            return Response({"detail": "Jeton invalide"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_205_RESET_CONTENT)