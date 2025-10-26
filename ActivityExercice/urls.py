from django.urls import path
from . import views

app_name = 'activity'

urlpatterns = [
    # ActiviteExercice URLs
    path('', views.liste_activites, name='liste_activites'),
    path('<int:id>/', views.detail_activite, name='detail_activite'),
    path('ajouter/', views.ajouter_activite, name='ajouter_activite'),
    path('supprimer/<int:id>/', views.supprimer_activite, name='supprimer_activite'),
    path('modifier/<int:id>/', views.modifier_activite, name='modifier_activite'),

    # TypeExercice URLs (CRUD)
    path('types/', views.liste_types_exercice, name='liste_types_exercice'),
    path('types/ajouter/', views.ajouter_type_exercice, name='ajouter_type_exercice'),
    path('types/<int:id>/', views.detail_type_exercice, name='detail_type_exercice'),
    path('types/modifier/<int:id>/', views.modifier_type_exercice, name='modifier_type_exercice'),
    path('types/supprimer/<int:id>/', views.supprimer_type_exercice, name='supprimer_type_exercice'),

    # API
    path('api/activites/', views.api_activites, name='api_activites'),
    path('api/types/', views.api_types_exercice, name='api_types_exercice'),
]