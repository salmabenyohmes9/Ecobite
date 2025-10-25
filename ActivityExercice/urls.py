from django.urls import path
from . import views

app_name = 'activity'

urlpatterns = [
    path('', views.liste_activites, name='liste_activites'),
    path('<int:id>/', views.detail_activite, name='detail_activite'),
    path('ajouter/', views.ajouter_activite, name='ajouter_activite'),
    path('api/activites/', views.api_activites, name='api_activites'),
]