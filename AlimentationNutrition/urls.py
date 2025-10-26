from django.urls import path
from . import views

# Note: This app is included in both 'alimentation/' and 'durabilite/' routes
# All URLs should work regardless of the parent path

app_name = 'alimentationnutrition'  # ← Changed for namespace resolution

urlpatterns = [
    # Aliment URLs (CRUD)
    path('aliments/', views.liste_aliments, name='liste_aliments'),
    path('aliments/<int:id>/', views.detail_aliment, name='detail_aliment'),
    path('aliments/ajouter/', views.ajouter_aliment, name='ajouter_aliment'),
    path('aliments/modifier/<int:id>/', views.modifier_aliment, name='modifier_aliment'),
    path('aliments/supprimer/<int:id>/', views.supprimer_aliment, name='supprimer_aliment'),

    # Regime URLs (CRUD)
    path('regimes/', views.liste_regimes, name='liste_regimes'),
    path('regimes/<int:id>/', views.detail_regime, name='detail_regime'),
    path('regimes/ajouter/', views.ajouter_regime, name='ajouter_regime'),
    path('regimes/modifier/<int:id>/', views.modifier_regime, name='modifier_regime'),
    path('regimes/supprimer/<int:id>/', views.supprimer_regime, name='supprimer_regime'),

    # DurabilitéLifestyle URLs (CRUD) - accessible via /durabilite/ or /alimentation/durabilite/
    path('durabilite/', views.liste_durabilite, name='liste_durabilite'),
    path('durabilite/ajouter/', views.ajouter_durabilite, name='ajouter_durabilite'),
    path('durabilite/<int:id>/', views.detail_durabilite, name='detail_durabilite'),
    path('durabilite/modifier/<int:id>/', views.modifier_durabilite, name='modifier_durabilite'),
    path('durabilite/supprimer/<int:id>/', views.supprimer_durabilite, name='supprimer_durabilite'),

    # RoutineQuotidienne URLs (CRUD) - accessible via /durabilite/ or /alimentation/durabilite/
    path('routines/', views.liste_routines, name='liste_routines'),
    path('routines/ajouter/', views.ajouter_routine, name='ajouter_routine'),
    path('routines/<int:id>/', views.detail_routine, name='detail_routine'),
    path('routines/modifier/<int:id>/', views.modifier_routine, name='modifier_routine'),
    path('routines/supprimer/<int:id>/', views.supprimer_routine, name='supprimer_routine'),

    # EquilibreNutritif URLs (CRUD)
    path('equilibres/', views.liste_equilibres, name='liste_equilibres'),
    path('equilibres/ajouter/', views.ajouter_equilibre, name='ajouter_equilibre'),
    path('equilibres/<int:id>/', views.detail_equilibre, name='detail_equilibre'),
    path('equilibres/modifier/<int:id>/', views.modifier_equilibre, name='modifier_equilibre'),
    path('equilibres/supprimer/<int:id>/', views.supprimer_equilibre, name='supprimer_equilibre'),

    # API - accessible via /durabilite/ or /alimentation/api/
    path('api/aliments/', views.api_aliments, name='api_aliments'),
    path('api/durabilite/', views.api_durabilite, name='api_durabilite'),
    path('api/routines/', views.api_routines, name='api_routines'),
]

# Additional URL patterns for direct durabilite route
# These will be used when the app is included as 'durabilite/'
urlpatterns += [
    # Root durabilite URLs (for /durabilite/ route)
    path('', views.liste_durabilite, name='home_durabilite'),
    path('ajouter/', views.ajouter_durabilite, name='home_ajouter_durabilite'),
    path('<int:id>/', views.detail_durabilite, name='home_detail_durabilite'),
    path('modifier/<int:id>/', views.modifier_durabilite, name='home_modifier_durabilite'),
    path('supprimer/<int:id>/', views.supprimer_durabilite, name='home_supprimer_durabilite'),

    # Root routines URLs (for /durabilite/ route)
    path('routines/', views.liste_routines, name='home_routines'),
    path('routines/ajouter/', views.ajouter_routine, name='home_ajouter_routine'),
    path('routines/<int:id>/', views.detail_routine, name='home_detail_routine'),
    path('routines/modifier/<int:id>/', views.modifier_routine, name='home_modifier_routine'),
    path('routines/supprimer/<int:id>/', views.supprimer_routine, name='home_supprimer_routine'),

    # Root equilibres URLs (for /durabilite/ route)
    path('equilibres/', views.liste_equilibres, name='home_equilibres'),
    path('equilibres/ajouter/', views.ajouter_equilibre, name='home_ajouter_equilibre'),
    path('equilibres/<int:id>/', views.detail_equilibre, name='home_detail_equilibre'),
    path('equilibres/modifier/<int:id>/', views.modifier_equilibre, name='home_modifier_equilibre'),
    path('equilibres/supprimer/<int:id>/', views.supprimer_equilibre, name='home_supprimer_equilibre'),

    # Root API URLs (for /durabilite/ route)
    path('api/', views.api_durabilite, name='home_api_durabilite'),
    path('api/routines/', views.api_routines, name='home_api_routines'),
]