from django.urls import path
from . import views

app_name = 'recommandation'

urlpatterns = [
    path('scores/', views.liste_scores, name='liste_scores'),
    path('scores/ajouter/', views.ajouter_score, name='ajouter_score'),
    path('recommandations/', views.liste_recommandations, name='liste_recommandations'),
    path('recommandations/ajouter/', views.ajouter_recommandation, name='ajouter_recommandation'),
    path('recommandations/<int:pk>/modifier/', views.modifier_recommandation, name='modifier_recommandation'),
    path('recommandations/<int:pk>/supprimer/', views.supprimer_recommandation, name='supprimer_recommandation'),
    path('api/scores/', views.api_scores, name='api_scores'),
]