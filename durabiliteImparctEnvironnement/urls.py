from django.urls import path
from . import views

app_name = 'durabilite'

urlpatterns = [
    path('empreintes/', views.liste_empreintes, name='liste_empreintes'),
    path('empreintes/ajouter/', views.ajouter_empreinte, name='ajouter_empreinte'),
    path('saisonnalites/', views.liste_saisonnalites, name='liste_saisonnalites'),
    path('saisonnalites/ajouter/', views.ajouter_saisonnalite, name='ajouter_saisonnalite'),
    path('api/empreintes/', views.api_empreintes, name='api_empreintes'),
]