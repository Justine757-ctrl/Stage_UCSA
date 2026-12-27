from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken


class JWTAuthentificationAvecDeconnexion(JWTAuthentication):
    """Refuse aussi le jeton d'accès d'une session déconnectée (CA-US01.3).

    Le jeton d'accès porte dans « session » l'identifiant (jti) du jeton de
    rafraîchissement dont il est issu : si celui-ci est en liste noire, la
    session est terminée.
    """

    def get_validated_token(self, raw_token):
        token = super().get_validated_token(raw_token)
        session = token.get("session")
        if session and BlacklistedToken.objects.filter(token__jti=session).exists():
            raise InvalidToken("Session terminée : reconnectez-vous.")
        return token
