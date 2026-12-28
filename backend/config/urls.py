from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from comptes.serializers import JetonAvecRoleSerializer
from comptes.views import DeconnexionView, MoiView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/connexion/",
         TokenObtainPairView.as_view(serializer_class=JetonAvecRoleSerializer, permission_classes=[])),
    path("api/auth/rafraichir/", TokenRefreshView.as_view(permission_classes=[])),
    path("api/auth/deconnexion/", DeconnexionView.as_view()),
    path("api/auth/moi/", MoiView.as_view()),
    path("api/", include("campagnes.urls")),
]
