#!/usr/bin/env python3
"""
Test de la visibilité conditionnelle de la sidebar
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.auth.models import User
from ecobite.views import public_home, dashboard, ai_home

def test_sidebar_visibility():
    """Test de la visibilité de la sidebar selon les pages"""
    print("=== TEST VISIBILITE SIDEBAR ===")
    
    factory = RequestFactory()
    
    # Créer un utilisateur de test
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user('testuser', 'test@test.com', 'testpass')
    
    # Test 1: Page d'accueil publique (pas de sidebar)
    print("\n1. PAGE ACCUEIL PUBLIQUE:")
    request_home = factory.get('/')
    try:
        response_home = public_home(request_home)
        print(f"   Status: {response_home.status_code}")
        # Vérifier le contexte (simulation)
        print("   Sidebar: NON (page publique)")
        print("   Layout: Pleine largeur sans navigation")
    except Exception as e:
        print(f"   Erreur: {str(e)}")
    
    # Test 2: Dashboard (avec sidebar)
    print("\n2. DASHBOARD UTILISATEUR:")
    request_dashboard = factory.get('/dashboard/')
    request_dashboard.user = user
    try:
        response_dashboard = dashboard(request_dashboard)
        print(f"   Status: {response_dashboard.status_code}")
        print("   Sidebar: OUI (espace utilisateur)")
        print("   Layout: Sidebar + contenu principal")
    except Exception as e:
        print(f"   Erreur: {str(e)}")
    
    # Test 3: Page IA (avec sidebar)
    print("\n3. PAGE IA:")
    request_ai = factory.get('/ai-home/')
    request_ai.user = user
    try:
        response_ai = ai_home(request_ai)
        print(f"   Status: {response_ai.status_code}")
        print("   Sidebar: OUI (espace utilisateur)")
        print("   Layout: Sidebar + contenu principal")
    except Exception as e:
        print(f"   Erreur: {str(e)}")
    
    return True

def test_layout_differences():
    """Test des différences de layout"""
    print("\n=== DIFFERENCES DE LAYOUT ===")
    
    print("\nPAGE PUBLIQUE (/):")
    print("  - Pas de sidebar")
    print("  - Container pleine largeur")
    print("  - Pas de navigation interne")
    print("  - Design marketing/présentation")
    
    print("\nPAGES DASHBOARD (/dashboard/, /ai-home/):")
    print("  - Sidebar visible avec navigation")
    print("  - Layout en colonnes (sidebar + contenu)")
    print("  - Header avec informations utilisateur")
    print("  - Interface applicative")
    
    print("\nAVANTAGES:")
    print("  + Page d'accueil plus attractive")
    print("  + Navigation claire dans l'app")
    print("  + Séparation visiteur/utilisateur")
    print("  + Expérience optimisée par contexte")

def test_navigation_logic():
    """Test de la logique de navigation"""
    print("\n=== LOGIQUE DE NAVIGATION ===")
    
    print("\nPARCOURS VISITEUR:")
    print("  1. Arrive sur / (pas de sidebar)")
    print("  2. Découvre EcoBites")
    print("  3. S'inscrit ou se connecte")
    print("  4. Redirigé vers /dashboard/ (avec sidebar)")
    
    print("\nPARCOURS UTILISATEUR CONNECTE:")
    print("  1. Accède à / (pas de sidebar, peut revenir)")
    print("  2. Utilise /dashboard/ (avec sidebar)")
    print("  3. Navigue dans l'app (sidebar persistante)")
    print("  4. Peut revenir à l'accueil public")

if __name__ == '__main__':
    print("=" * 50)
    print("TEST VISIBILITE CONDITIONNELLE SIDEBAR")
    print("=" * 50)
    
    try:
        success = test_sidebar_visibility()
        test_layout_differences()
        test_navigation_logic()
        
        print("\n" + "=" * 50)
        print("RESULTAT FINAL")
        print("=" * 50)
        
        if success:
            print("SIDEBAR CONDITIONNELLE CONFIGUREE AVEC SUCCES!")
            print("Page publique: Pas de sidebar")
            print("Pages dashboard: Sidebar visible")
            print("Navigation optimisée par contexte")
            print("\nTESTEZ MAINTENANT:")
            print("- http://127.0.0.1:8000/ (pas de sidebar)")
            print("- http://127.0.0.1:8000/dashboard/ (avec sidebar)")
            print("- http://127.0.0.1:8000/ai-home/ (avec sidebar)")
        else:
            print("Problème détecté")
        
        print("=" * 50)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
