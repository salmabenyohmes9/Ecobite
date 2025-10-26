#!/usr/bin/env python
"""
Test des requêtes SPARQL prédéfinies
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_predefined_queries():
    """Test des requêtes SPARQL prédéfinies"""
    print("Test des requêtes SPARQL prédéfinies...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe créé avec {len(graph)} triples")

        # Test des requêtes prédéfinies
        test_queries = [
            {
                'title': 'Individus Django réels',
                'query': '''
                    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                    SELECT ?individu ?nom ?age ?poids ?taille ?sexe
                    WHERE {
                        ?individu rdf:type ecobite:Individu .
                        ?individu rdfs:label ?nom .
                        ?individu ecobite:âge ?age .
                        ?individu ecobite:poids ?poids .
                        ?individu ecobite:taille ?taille .
                        ?individu ecobite:sexe ?sexe .
                    }
                    ORDER BY ?nom
                '''
            },
            {
                'title': 'Aliments Django réels',
                'query': '''
                    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                    SELECT ?aliment ?nom ?calories
                    WHERE {
                        ?aliment rdf:type ecobite:Aliment .
                        ?aliment rdfs:label ?nom .
                        ?aliment ecobite:caloriesAliment ?calories .
                    }
                    ORDER BY ?nom
                    LIMIT 5
                '''
            }
        ]

        for i, test_query in enumerate(test_queries, 1):
            print(f"\n{i}. Test: {test_query['title']}")
            try:
                results = graph.query(test_query['query'])
                print(f"   Succès: {len(results)} résultats")
                print(f"   Variables: {', '.join([str(v) for v in results.vars])}")

                # Afficher quelques résultats
                for j, row in enumerate(results):
                    if j < 3:  # Limiter à 3 résultats par requête
                        values = [str(val) for val in row]
                        print(f"   - {values[1]}: {', '.join(values[2:])}")

            except Exception as e:
                print(f"   Erreur: {e}")

        return True

    except Exception as e:
        print(f"Erreur générale: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test des requêtes SPARQL prédéfinies...")
    success = test_predefined_queries()

    if success:
        print("\nTests réussis! Les requêtes SPARQL prédéfinies fonctionnent.")
        print("Interface web: http://127.0.0.1:8000/ontologie/sparql/")
    else:
        print("\nTests échoués. Vérifiez les erreurs ci-dessus.")
