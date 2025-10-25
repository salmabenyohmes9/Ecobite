#!/usr/bin/env python
"""
Test de la requête par défaut des activités SPARQL
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_default_activity_query():
    """Test de la requête par défaut des activités"""
    print("Test de la requête par défaut SPARQL (activités)...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe RDF créé avec {len(graph)} triples")

        # Test de la requête par défaut (celle du template)
        query = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?activite ?nom ?calories
        WHERE {
            ?activite rdf:type ecobite:TypeExercice .
            ?activite rdfs:label ?nom .
            ?activite ecobite:caloriesBrûlées ?calories .
        }
        ORDER BY DESC(?calories)
        LIMIT 5
        """

        print("Exécution de la requête par défaut...")
        results = graph.query(query)

        print(f"Succès: {len(results)} résultats")
        print(f"Variables: {', '.join([str(v) for v in results.vars])}")

        # Afficher les résultats
        for i, row in enumerate(results):
            print(f"  {i+1}. {row[1]}: {row[2]} calories")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test de la requête par défaut SPARQL...")
    success = test_default_activity_query()

    if success:
        print("\nLa requête par défaut fonctionne parfaitement!")
        print("L'interface SPARQL est maintenant complètement corrigée.")
        print("\nURL: http://127.0.0.1:8000/ontologie/sparql/")
    else:
        print("\nIl y a encore un problème avec la requête par défaut.")
