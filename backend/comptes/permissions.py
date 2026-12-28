from rest_framework.permissions import BasePermission
from .models import Role


class EstResponsable(BasePermission):
    """Autorise uniquement le responsable des stages (vérifié côté serveur, ENF02)."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == Role.RESPONSABLE
        )
