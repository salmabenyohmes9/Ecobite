"""
URL configuration for ecobite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views
from ontologie.views import rdf_export

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.public_home, name='public_home'),
    path('dashboard/', views.dashboard, name='home'),
    path('ai-home/', views.ai_home, name='ai_home'),
    path('my-dashboard/', views.my_dashboard, name='my_dashboard'),
    path('userprofil/', include('userprofil.urls', namespace='userprofil')),
    path('activity/', include('ActivityExercice.urls', namespace='activity')),
    path('alimentation/', include('AlimentationNutrition.urls', namespace='alimentationnutrition')),
    path('durabilite/', include('AlimentationNutrition.urls', namespace='durabilite')),  # ← Redirige vers AlimentationNutrition
    path('recommandation/', include('RecommandationScore.urls', namespace='recommandation')),
    path('ontologie/', include('ontologie.urls')),
    path('rdf/', views.rdf_export, name='rdf_export'),
    path('rdf/download/', views.rdf_download, name='rdf_download'),
    
    # URLs d'authentification personnalisées
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', views.custom_logout, name='logout'),  # ← Utilise notre vue personnalisée
    path('accounts/register/', views.register, name='register'),  # ← URL d'inscription
    
    path('api/', include([
        path('individus/', include('userprofil.urls', namespace='api_userprofil')),
        path('activites/', include('ActivityExercice.urls', namespace='api_activity')),
        path('aliments/', include('AlimentationNutrition.urls', namespace='api_alimentationnutrition')),
        path('durabilite/', include('AlimentationNutrition.urls', namespace='api_durabilite')),  # ← Redirige vers AlimentationNutrition
        path('recommandations/', include('RecommandationScore.urls', namespace='api_recommandation')),
    ])),
]