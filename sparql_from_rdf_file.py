#!/usr/bin/env python
"""
Interface SPARQL utilisant le fichier RDF comme base de données
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from rdflib import Graph

def query_rdf_file(query, rdf_file_path='c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'):
    """Exécute une requête SPARQL sur le fichier RDF"""
    try:
        # Charger le graphe depuis le fichier
        graph = Graph()
        graph.parse(rdf_file_path, format='xml')

        # Exécuter la requête
        results = graph.query(query)

        # Retourner les résultats formatés
        return {
            'success': True,
            'results': list(results),
            'variables': [str(v) for v in results.vars],
            'count': len(results)
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def sparql_interface_from_file():
    """Interface SPARQL utilisant le fichier RDF"""
    print("=== INTERFACE SPARQL - FICHIER RDF ===")

    # Exemples de requêtes
    queries = {
        '1': {
            'name': 'Tous les individus',
            'query': '''
                SELECT ?individu ?nom ?poids ?taille
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
                    ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
                }
                ORDER BY ?nom
            '''
        },
        '2': {
            'name': 'IMC > 25',
            'query': '''
                SELECT ?individu ?nom ?poids ?taille
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
                    ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
                    FILTER ((?poids / ((?taille/100)^2)) > 25)
                }
                ORDER BY DESC((?poids / ((?taille/100)^2)))
            '''
        },
        '3': {
            'name': 'Aliments par calories',
            'query': '''
                SELECT ?aliment ?nom ?calories
                WHERE {
                    ?aliment rdf:type <http://example.org/ontologie_vie_durable#Aliment> .
                    ?aliment rdfs:label ?nom .
                    ?aliment <http://example.org/ontologie_vie_durable#caloriesAliment> ?calories .
                }
                ORDER BY DESC(?calories)
                LIMIT 5
            '''
        }
    }

    # Afficher le menu
    print("Choisissez une requête:")
    for key, query_info in queries.items():
        print(f"{key}. {query_info['name']}")

    print("0. Quitter")
    choice = input("\nVotre choix: ")

    if choice == '0':
        return
    elif choice in queries:
        query_info = queries[choice]
        print(f"\nExécution: {query_info['name']}")
        print("=" * 50)

        result = query_rdf_file(query_info['query'])

        if result['success']:
            print(f"✅ {result['count']} résultats trouvés")
            print(f"Variables: {', '.join(result['variables'])}")

            for i, row in enumerate(result['results'], 1):
                values = [str(val) for val in row]
                print(f"{i"2d"}. {' | '.join(values)}")
        else:
            print(f"❌ Erreur: {result['error']}")

        print("=" * 50)

    # Demander une requête personnalisée
    print("\nEntrez votre propre requête SPARQL (ou 'quit' pour sortir):")
    while True:
        user_query = input("SPARQL> ")
        if user_query.lower() in ['quit', 'exit', 'q']:
            break

        if user_query.strip():
            result = query_rdf_file(user_query)
            if result['success']:
                print(f"✅ {result['count']} résultats")
                for i, row in enumerate(result['results'], 1):
                    values = [str(val) for val in row]
                    print(f"{i"2d"}. {' | '.join(values)}")
            else:
                print(f"❌ Erreur: {result['error']}")

if __name__ == "__main__":
    print("Interface SPARQL - Utilisation du fichier RDF comme base de données")
    sparql_interface_from_file()
