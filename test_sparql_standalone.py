#!/usr/bin/env python
"""
Test de l'interface SPARQL
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_sparql_basic():
    """Test de base du graphe RDF"""
    print("Test du graphe RDF...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe créé avec {len(graph)} triples")

        # Test d'une requête simple
        query = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?individu ?nom WHERE {
            ?individu rdf:type ecobite:Individu .
            ?individu rdfs:label ?nom .
        } LIMIT 5
        """

        print("Exécution de la requête...")
        results = graph.query(query)

        print(f"Requête exécutée: {len(results)} résultats")
        print("Variables:", [str(v) for v in results.vars])

        for i, row in enumerate(results):
            print(f"  {i+1}. {row[1]} ({row[0]})")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test de l'interface SPARQL...")
    success = test_sparql_basic()

    if success:
        print("\nTests réussis! L'interface SPARQL devrait fonctionner.")
        print("URL: http://127.0.0.1:8000/ontologie/sparql/")
    else:
        print("\nTests échoués. Vérifiez les erreurs ci-dessus.")
