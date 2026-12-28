from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class JetonAvecRoleSerializer(TokenObtainPairSerializer):
    """Ajoute le rôle de l'utilisateur dans le jeton JWT (US01)."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        return token