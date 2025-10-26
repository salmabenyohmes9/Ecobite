#!/usr/bin/env python
"""
Test de la requête exacte de l'utilisateur
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_user_query():
    """Test de la requête exacte de l'utilisateur"""
    print("Test de la requête SPARQL de l'utilisateur...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe RDF créé avec {len(graph)} triples")

        # Test de la requête exacte de l'utilisateur
        query = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?score ?individuNom ?scorePhysique ?scoreNutritionnel
        WHERE {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:individu ?individu .
            ?score ecobite:scorePhysique ?scorePhysique .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
            ?individu rdfs:label ?individuNom .
        }
        ORDER BY DESC(?scorePhysique)
        """

        print("Exécution de la requête de l'utilisateur...")
        results = graph.query(query)

        print(f"Succès: {len(results)} résultats")
        print(f"Variables: {', '.join([str(v) for v in results.vars])}")

        # Afficher les résultats
        for i, row in enumerate(results):
            print(f"  {i+1}. {row[1]}: Physique {row[2]}%, Nutrition {row[3]}%")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test de la requête SPARQL de l'utilisateur...")
    success = test_user_query()

    if success:
        print("\nLa requête de l'utilisateur fonctionne maintenant!")
        print("L'interface SPARQL peut maintenant gérer les scores de bien-être.")
    else:
        print("\nLa requête de l'utilisateur ne fonctionne toujours pas.")
