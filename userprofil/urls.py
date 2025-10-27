from django.urls import path
from . import views

app_name = 'userprofil'

urlpatterns = [
    path('', views.liste_individus, name='liste_individus'),
    path('<int:id>/', views.detail_individu, name='detail_individu'),
    path('<int:id>/modifier/', views.modifier_individu, name='modifier_individu'),
    path('ajouter/', views.ajouter_individu, name='ajouter_individu'),
    path('api/individus/', views.api_individus, name='api_individus'),
    path('supprimer_individus/<int:id>/', views.supprimer_individus, name='supprimer_individus'),
]