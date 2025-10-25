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
    path('', views.dashboard, name='home'),
    path('userprofil/', include('userprofil.urls')),
    path('activity/', include('ActivityExercice.urls')),
    path('alimentation/', include('AlimentationNutrition.urls')),
    path('durabilite/', include('durabiliteImparctEnvironnement.urls')),
    path('recommandation/', include('RecommandationScore.urls')),
    path('ontologie/', include('ontologie.urls')),
    path('rdf/', views.rdf_export, name='rdf_export'),
    path('rdf/download/', views.rdf_download, name='rdf_download'),
    
    # URLs d'authentification personnalisées
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', views.custom_logout, name='logout'),  # ← Utilise notre vue personnalisée
    
    path('api/', include([
        path('individus/', include('userprofil.urls')),
        path('activites/', include('ActivityExercice.urls')),
        path('aliments/', include('AlimentationNutrition.urls')),
        path('durabilite/', include('durabiliteImparctEnvironnement.urls')),
        path('recommandations/', include('RecommandationScore.urls')),
    ])),
]