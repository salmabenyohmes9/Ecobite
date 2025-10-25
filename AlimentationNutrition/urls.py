from django.urls import path
from . import views

app_name = 'alimentation'

urlpatterns = [
    path('aliments/', views.liste_aliments, name='liste_aliments'),
    path('aliments/<int:id>/', views.detail_aliment, name='detail_aliment'),
    path('aliments/ajouter/', views.ajouter_aliment, name='ajouter_aliment'),
    path('regimes/', views.liste_regimes, name='liste_regimes'),
    path('regimes/ajouter/', views.ajouter_regime, name='ajouter_regime'),
    path('api/aliments/', views.api_aliments, name='api_aliments'),
]