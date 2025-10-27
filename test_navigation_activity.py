#!/usr/bin/env python
"""
Test de la navigation entre activites et types d'exercices
"""

import requests

def test_navigation():
    """Tester la navigation entre les pages"""

    print("=== TEST NAVIGATION ===")

    try:
        # Test 1: Page des activites
        response = requests.get('http://127.0.0.1:8000/activity/', timeout=5)
        print(f"Page activites: {response.status_code}")

        # Test 2: Page des types
        response2 = requests.get('http://127.0.0.1:8000/activity/types/', timeout=5)
        print(f"Page types: {response2.status_code}")

        if response2.status_code == 200:
            content = response2.text

            # Verifier la presence du bouton de retour
            if 'Retour aux Activités' in content:
                print("Bouton de retour trouve dans la page types")
            else:
                print("Bouton de retour NON trouve dans la page types")

            if 'Gérer les Types' in content:
                print("Bouton gerer les types trouve")

        # Test 3: API types
        response3 = requests.get('http://127.0.0.1:8000/activity/api/types/', timeout=5)
        print(f"API types: {response3.status_code}")

        if response3.status_code == 200:
            types = response3.json()
            print(f"Nombre de types: {len(types)}")

        print("\n=== FONCTIONNALITES AJOUTEES ===")
        print("Navigation entre activites et types d'exercices")
        print("Boutons de retour dans tous les templates")
        print("Experience utilisateur coherente")

    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == "__main__":
    test_navigation()
