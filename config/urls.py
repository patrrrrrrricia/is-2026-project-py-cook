from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from recipes.views import salveaza_reteta, search_ingredients_view, home_view, recipe_detail_view, favorit_view, favorite_view
from accounts.views import register_page_view, login_page_view, moderare_page_view, logout_page_view
from assistant.views import genereaza_reteta_ai_view, reteta_ai_view

urlpatterns = [
    # Paginile site-ului legate dinamic
    path('', home_view, name='home'),
    path('search/', search_ingredients_view, name='search_ingredients'),
    path('add-recipe/', salveaza_reteta, name='add_recipe'),
    path('recipe/<int:pk>/', recipe_detail_view, name='recipe_detail'),
    path('recipe/<int:pk>/favorit/', favorit_view, name='favorit'),          # NOU: butonul ❤️
    path('favorite/', favorite_view, name='favorite'),                       # NOU: pagina „Favoritele mele”
    path('register/', register_page_view, name='register'),
    path('login/', login_page_view, name='login'),
    path('logout/', logout_page_view, name='logout_page'),
    path('moderare/', moderare_page_view, name='moderare'),
    path('ai/genereaza/', genereaza_reteta_ai_view, name='generate_ai'),
    path('ai/reteta/<int:pk>/', reteta_ai_view, name='reteta_ai'),

    # Admin și API
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
    path('api/recipes/', include('recipes.urls')),
    path('api/assistant/', include('assistant.urls')),
]

# în modul de dezvoltare, Django servește și pozele încărcate (folderul media/)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)