from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class JetonAvecRoleSerializer(TokenObtainPairSerializer):
    """Ajoute le rôle de l'utilisateur dans le jeton JWT (US01)."""

    default_error_messages = {
        "no_active_account": "Identifiants incorrects ou compte inactif.",
    }

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        # Recopié dans le jeton d'accès : relie les deux jetons (CA-US01.3)
        token["session"] = token["jti"]
        return token
