#!/usr/bin/env python
"""
Test final après correction de l'erreur NoReverseMatch
"""

import os
import sys
import django
import time

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

def test_django_server():
    """Test du serveur Django après corrections"""
    print("=== TEST FINAL DJANGO ===")

    # Attendre que le serveur démarre
    print("Attente du démarrage du serveur...")
    time.sleep(3)

    try:
        import requests

        # Test des pages principales
        test_urls = [
            ('http://127.0.0.1:8000/', 'Page d\'accueil'),
            ('http://127.0.0.1:8000/ontologie/', 'Ontologie principale'),
            ('http://127.0.0.1:8000/ontologie/rdf/', 'Export RDF'),
            ('http://127.0.0.1:8000/ontologie/sparql/', 'Interface SPARQL'),
            ('http://127.0.0.1:8000/ontologie/sparql/insert/', 'Insertion SPARQL'),
            ('http://127.0.0.1:8000/alimentation/aliments/', 'Liste aliments'),
            ('http://127.0.0.1:8000/activity/', 'Liste activités'),
            ('http://127.0.0.1:8000/recommandation/scores/', 'Liste scores'),
            ('http://127.0.0.1:8000/userprofil/', 'Liste profils'),
        ]

        success_count = 0

        for url, description in test_urls:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    print(f"SUCCES: {description}: {response.status_code}")
                    success_count += 1
                else:
                    print(f"ATTENTION: {description}: {response.status_code}")
            except Exception as e:
                print(f"ERREUR: {description}: {e}")

        print(f"\n=== RESULTATS ===")
        print(f"SUCCES: {success_count}/{len(test_urls)} URLs fonctionnelles")

        if success_count == len(test_urls):
            print("SUCCES: TOUTES LES URLS FONCTIONNENT !")
            print("L'erreur NoReverseMatch a été résolue !")
            return True
        else:
            print("ATTENTION: Certaines URLs ont encore des problèmes")
            return False

    except Exception as e:
        print(f"ERREUR de test: {e}")
        return False

if __name__ == "__main__":
    print("Test final apres correction de l'erreur NoReverseMatch...")
    success = test_django_server()

    if success:
        print("\nSUCCES: PROBLEME COMPLETEMENT RESOLU !")
        print("Votre application Django EcoBites fonctionne parfaitement !")
    else:
        print("\nATTENTION: Il reste encore des problèmes à résoudre.")
