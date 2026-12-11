from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import RegisterView, LogoutView, PendingRecipesView, ModerateRecipeView

urlpatterns = [
    # Ruta pentru API-ul de inregistrare (JSON)
    path('register/', RegisterView.as_view(), name='api_register'),

    # Ruta pentru API-ul de Token JWT (dacă il folosim pentru teste cu Postman/frontend separat)
    path('login/', TokenObtainPairView.as_view(), name='login_token'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('logout/', LogoutView.as_view(), name='logout'),

    path('moderare/', PendingRecipesView.as_view(), name='moderare_lista'),
    path('moderare/<int:pk>/<str:actiune>/', ModerateRecipeView.as_view(), name='moderare_actiune'),
]