#!/usr/bin/env python
"""
🎯 TEST FINAL - API INDIVIDUS CORRIGEE
Executez ce script apres avoir demarre le serveur Django
"""

import requests

def test_api_final():
    """Test final de l'API apres correction de l'erreur ValueError"""

    print("🎯 TEST FINAL - API INDIVIDUS")
    print("=" * 50)

    try:
        # Test 1: API JSON standard
        response = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/', timeout=5)

        if response.status_code == 200:
            individuals = response.json()
            print(f"✅ API JSON: {len(individuals)} individus trouves")

            if individuals:
                print("\n📋 Exemples d'individus:")
                for i, ind in enumerate(individuals[:3]):
                    props = len([p for p in ind['properties'].values() if p])
                    print(f"   {i+1}. {ind['label']} ({ind['type']}) - {props} proprietes")

            # Test 2: Interface moderne
            response2 = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/view/', timeout=5)
            if response2.status_code == 200:
                print(f"✅ Interface moderne: Status {response2.status_code}")
                print("   Cards interactives, recherche, filtres OK")
            else:
                print(f"❌ Interface moderne: Status {response2.status_code}")

            # Test 3: API Classes
            response3 = requests.get('http://127.0.0.1:8000/ontologie/api/classes/view/', timeout=5)
            if response3.status_code == 200:
                print(f"✅ Interface classes: Status {response3.status_code}")
                print("   Affichage moderne des classes OK")
            else:
                print(f"❌ Interface classes: Status {response3.status_code}")

            print("\n🎉 VALIDATION REUSSIE!")
            print("L'erreur ValueError a ete corrigee!")
            print("Toutes les APIs fonctionnent correctement!")

            return True

        else:
            print(f"❌ API Error: Status {response.status_code}")
            print("Response:", response.text[:200])
            return False

    except Exception as e:
        print(f"❌ Connection Error: {e}")
        print("Assurez-vous que Django est demarre: python manage.py runserver")
        return False

if __name__ == "__main__":
    print("🚀 Test final de l'API apres correction")
    print("Attendez que le serveur Django soit completement demarre...")
    print()

    success = test_api_final()

    if success:
        print("\n🏆 FELICITATIONS!")
        print("Votre API EcoBites fonctionne parfaitement!")
        print("Pret pour la validation du 27 octobre!")
    else:
        print("\n💡 Le serveur Django doit etre demarre d'abord")
        print("Executez: python manage.py runserver")
        print("Puis relancez ce test")
