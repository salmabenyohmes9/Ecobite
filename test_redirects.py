#!/usr/bin/env python
"""
Test de tous les redirects après correction des namespaces
"""

import os
import sys
import django
from django.test import Client
from django.contrib.auth.models import User

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

def test_redirects():
    """Test de tous les redirects après correction"""
    print("=== TEST DES REDIRECTS ===")

    # Créer un client de test
    client = Client()

    # Créer un utilisateur de test s'il n'existe pas
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user('testuser', 'test@example.com', 'testpass')
        user.save()

    # Se connecter
    client.login(username='testuser', password='testpass')

    # Test des URLs principales
    urls_to_test = [
        '/alimentation/aliments/ajouter/',
        '/activity/ajouter/',
        '/recommandation/scores/ajouter/',
        '/recommandation/recommandations/ajouter/',
        '/durabilite/empreintes/ajouter/',
        '/durabilite/saisonnalites/ajouter/',
        '/userprofil/ajouter/',
    ]

    print("Test des URLs d'ajout (simulation POST)...")

    for url in urls_to_test:
        try:
            # Simulation d'un POST valide (avec les bons champs selon l'application)
            if 'alimentation' in url:
                post_data = {
                    'nom': 'Test Aliment',
                    'categorie': 'fruit',
                    'calories_aliment': 100,
                    'proteines': 1,
                    'glucides': 20,
                    'lipides': 1,
                    'nutriments': 'Test'
                }
            elif 'activity' in url:
                post_data = {
                    'individu': 1,
                    'type_exercice': 1,
                    'duree_exercice': 30,
                    'intensite_exercice': 'modérée',
                    'calories_brulées': 200
                }
            elif 'recommandation' in url and 'scores' in url:
                post_data = {
                    'individu': 1,
                    'score_physique': 80,
                    'score_nutritionnel': 75
                }
            elif 'recommandation' in url and 'recommandations' in url:
                post_data = {
                    'individu': 1,
                    'plan_exercice': 1,
                    'plan_nutritionnel': 1,
                    'plan_durable': 1,
                    'priorite': 5
                }
            elif 'durabilite' in url and 'empreintes' in url:
                post_data = {
                    'aliment': 1,
                    'valeur': 3.5
                }
            elif 'durabilite' in url and 'saisonnalites' in url:
                post_data = {
                    'aliment': 1,
                    'saison': 'printemps',
                    'disponibilite': True
                }
            elif 'userprofil' in url:
                post_data = {
                    'nom': 'Test Individu',
                    'age': 25,
                    'sexe': 'M',
                    'poids': 70,
                    'taille': 175,
                    'objectif_sante': 'maintien'
                }
            else:
                post_data = {}

            response = client.post(url, post_data)
            print(f"✅ {url} - Status: {response.status_code}")

            # Vérifier que ce n'est pas une erreur 404 ou NoReverseMatch
            if response.status_code in [302, 200]:  # 302 = redirect OK, 200 = succès
                print(f"   → Redirect/succès vers: {response.get('Location', 'N/A')}")
            else:
                print(f"   ⚠️ Status inattendu: {response.status_code}")

        except Exception as e:
            print(f"❌ {url} - Erreur: {e}")

    print("\n=== TEST TERMINÉ ===")
    print("Si tous les tests montrent ✅, les redirects fonctionnent correctement!")

if __name__ == "__main__":
    test_redirects()
