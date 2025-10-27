#!/usr/bin/env python
"""
Test de la requête SPARQL simple par défaut
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_simple_query():
    """Test de la requête simple par défaut"""
    print("Test de la requête SPARQL simple...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe créé avec {len(graph)} triples")

        # Test de la requête simple par défaut
        query = """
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
        """

        print("Exécution de la requête simple...")
        results = graph.query(query)

        print(f"Succès: {len(results)} résultats")
        print(f"Variables: {', '.join([str(v) for v in results.vars])}")

        # Afficher les résultats
        for i, row in enumerate(results):
            values = [str(val) for val in row]
            print(f"  {i+1}. {values[1]}: {values[2]} ans, {values[3]} kg, {values[4]} cm, {values[5]}")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test de la requête SPARQL par défaut...")
    success = test_simple_query()

    if success:
        print("\nLa requête par défaut fonctionne correctement!")
        print("L'interface SPARQL devrait maintenant fonctionner.")
    else:
        print("\nLa requête par défaut ne fonctionne pas.")
