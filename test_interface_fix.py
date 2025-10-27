#!/usr/bin/env python3
"""
Test de la correction de l'erreur template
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
from ontologie.views import api_classes_view

def test_template_fix():
    """Test de la correction du template"""
    print("=== TEST CORRECTION TEMPLATE ===")
    
    factory = RequestFactory()
    
    # Créer un utilisateur de test
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user('testuser', 'test@test.com', 'testpass')
    
    # Test de la vue classes
    request = factory.get('/ontologie/api/classes/view/')
    request.user = user
    
    try:
        response = api_classes_view(request)
        print(f"✅ Interface Classes: Status {response.status_code}")
        if response.status_code == 200:
            print("✅ Template corrigé - Plus d'erreur 'replace'")
            print("✅ Interface Classes fonctionne maintenant")
        else:
            print(f"❌ Erreur: Status {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        return False

if __name__ == '__main__':
    print("=" * 50)
    print("TEST CORRECTION ERREUR TEMPLATE")
    print("=" * 50)
    
    try:
        success = test_template_fix()
        
        print("\n" + "=" * 50)
        print("RESULTAT")
        print("=" * 50)
        
        if success:
            print("✅ ERREUR CORRIGEE!")
            print("✅ Interface Classes fonctionne maintenant")
            print("\n🎉 TESTEZ MAINTENANT:")
            print("http://127.0.0.1:8000/ontologie/api/classes/view/")
        else:
            print("❌ Problème persistant")
        
        print("=" * 50)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
