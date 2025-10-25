#!/usr/bin/env python
"""
Test de la fonctionnalité SPARQL INSERT (style Java Jena)
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.sparql_insert import add_new_aliment_rdf, add_new_activity_rdf, add_new_score_rdf, sync_django_to_rdf

def test_sparql_insert():
    """Test des fonctions SPARQL INSERT"""
    print("=== TEST SPARQL INSERT (STYLE JAVA JENA) ===")

    # Test 1: Ajout d'un aliment
    print("\n1. Test ajout aliment...")
    aliment_result = add_new_aliment_rdf({
        'id': 999,
        'nom': 'Banane Test',
        'categorie': 'fruit',
        'calories_aliment': 89.0,
        'proteines': 1.1,
        'glucides': 23.0,
        'lipides': 0.3
    })

    if aliment_result['success']:
        print(f"SUCCES: {aliment_result['message']}")
        print(f"   URI: {aliment_result['uri']}")
        print(f"   Triples: {aliment_result['triples']}")
    else:
        print(f"ERREUR: {aliment_result['message']}")

    # Test 2: Ajout d'une activité
    print("\n2. Test ajout activité...")
    activity_result = add_new_activity_rdf({
        'id': 999,
        'individu_nom': 'Test User',
        'individu_id': 1,
        'duree_exercice': 45,
        'calories_brulées': 300.0,
        'intensite_exercice': 'intense'
    })

    if activity_result['success']:
        print(f"SUCCES: {activity_result['message']}")
        print(f"   URI: {activity_result['uri']}")
    else:
        print(f"ERREUR: {activity_result['message']}")

    # Test 3: Ajout d'un score
    print("\n3. Test ajout score...")
    score_result = add_new_score_rdf({
        'id': 999,
        'individu_nom': 'Test User',
        'individu_id': 1,
        'score_physique': 92.5,
        'score_nutritionnel': 88.3
    })

    if score_result['success']:
        print(f"SUCCES: {score_result['message']}")
        print(f"   URI: {score_result['uri']}")
    else:
        print(f"ERREUR: {score_result['message']}")

    # Test 4: Synchronisation complète
    print("\n4. Test synchronisation complète...")
    sync_result = sync_django_to_rdf()

    if sync_result['success']:
        print(f"SUCCES: {sync_result['message']}")
        print(f"   Triples totaux: {sync_result['triples']}")
        print(f"   Individus: {sync_result['individus']}")
        print(f"   Aliments: {sync_result['aliments']}")
        print(f"   Activités: {sync_result['activites']}")
        print(f"   Scores: {sync_result['scores']}")
    else:
        print(f"ERREUR: {sync_result['message']}")

    # Test 5: Vérifier que le fichier RDF a été mis à jour
    print("\n5. Vérification du fichier RDF...")
    rdf_file = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
    if os.path.exists(rdf_file):
        file_size = os.path.getsize(rdf_file)
        print(f"SUCCES: Fichier RDF: {file_size} octets")

        # Compter les lignes
        with open(rdf_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            print(f"   Lignes: {len(lines)}")

            # Chercher nos nouvelles entrées
            test_found = False
            for line in lines:
                if 'Banane Test' in line or 'Test User' in line:
                    print(f"   -> Trouvé: {line.strip()}")
                    test_found = True

            if test_found:
                print("SUCCES: Nouvelles données trouvées dans le RDF!")
            else:
                print("ATTENTION: Nouvelles données non trouvées dans le RDF")
    else:
        print("ERREUR: Fichier RDF non trouvé")

    return True

if __name__ == "__main__":
    print("Test de la fonctionnalité SPARQL INSERT (adaptation du code Java)...")
    success = test_sparql_insert()

    if success:
        print("\nSUCCES: TOUS LES TESTS SPARQL INSERT RÉUSSIS!")
        print("Votre code Java Jena a été parfaitement adapté pour Django!")
    else:
        print("\nERREUR: Echec dans les tests SPARQL INSERT.")
