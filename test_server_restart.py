#!/usr/bin/env python
"""
Test rapide des URLs après redémarrage du serveur
"""

import os
import sys
import django
import requests
from django.test import Client

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

def test_server_status():
    """Test si le serveur Django répond"""
    print("=== TEST SERVEUR DJANGO ===")

    try:
        # Test de la page d'accueil
        response = requests.get('http://127.0.0.1:8000/', timeout=5)
        print(f"✅ Page d'accueil: {response.status_code}")

        # Test des URLs d'ajout (sans POST pour éviter les erreurs)
        test_urls = [
            'http://127.0.0.1:8000/alimentation/aliments/',
            'http://127.0.0.1:8000/activity/',
            'http://127.0.0.1:8000/recommandation/scores/',
            'http://127.0.0.1:8000/durabilite/empreintes/',
            'http://127.0.0.1:8000/userprofil/',
        ]

        for url in test_urls:
            try:
                response = requests.get(url, timeout=5)
                print(f"SUCCES: {url} - {response.status_code}")
            except Exception as e:
                print(f"ERREUR: {url} - {e}")

        # Test du SPARQL
        try:
            response = requests.get('http://127.0.0.1:8000/ontologie/sparql/', timeout=5)
            print(f"SUCCES: SPARQL Interface: {response.status_code}")
        except Exception as e:
            print(f"ERREUR: SPARQL Interface: {e}")

        # Test du RDF export
        try:
            response = requests.get('http://127.0.0.1:8000/ontologie/rdf/', timeout=5)
            print(f"SUCCES: RDF Export: {response.status_code}")
        except Exception as e:
            print(f"ERREUR: RDF Export: {e}")

        return True

    except Exception as e:
        print(f"ERREUR serveur: {e}")
        return False

if __name__ == "__main__":
    print("Test du serveur Django apres redemarrage...")
    success = test_server_status()

    if success:
        print("\nSUCCES: Serveur Django fonctionnel!")
        print("Pret a tester les formulaires d'ajout!")
    else:
        print("\nERREUR: Serveur Django non accessible.")
        print("Assurez-vous que le serveur est demarre avec: python manage.py runserver")
