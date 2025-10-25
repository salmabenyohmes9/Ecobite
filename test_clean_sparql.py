#!/usr/bin/env python
"""
Test de la requête SPARQL propre (sans caractères spéciaux)
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_clean_query():
    """Test d'une requête SPARQL propre"""
    print("Test d'une requête SPARQL propre...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe RDF créé avec {len(graph)} triples")

        # Requête SPARQL propre (sans caractères spéciaux)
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

        print("Exécution de la requête propre...")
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
    print("Test de requête SPARQL propre...")
    success = test_clean_query()

    if success:
        print("\nSUCCES: La requête SPARQL propre fonctionne parfaitement!")
        print("Le problème était les caractères spéciaux invisibles.")
        print("\nSOLUTION: Utilisez les requêtes prédéfinies ou tapez manuellement.")
    else:
        print("\nERREUR: La requête propre ne fonctionne pas.")
