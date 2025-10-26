#!/usr/bin/env python
"""
Test simple de l'interface SPARQL EcoBites
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_simple():
    """Test simple de la requête par défaut"""
    print("Test de l'interface SPARQL EcoBites")
    print("=" * 50)

    try:
        graph = create_rdf_graph()
        print(f"Graphe RDF cree avec {len(graph)} triples")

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

        print("Execution de la requete...")
        results = graph.query(query)

        print(f"Succes: {len(results)} resultats")
        print("Variables:", [str(v) for v in results.vars])

        # Afficher les résultats
        for i, row in enumerate(results):
            print(f"  {i+1}. {row[1]}: {row[2]} ans, {row[3]} kg, {row[4]} cm, {row[5]}")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test simple de l'interface SPARQL...")
    success = test_simple()

    if success:
        print("\nLa requete simple fonctionne!")
        print("L'interface SPARQL est prete.")
        print("\nURL: http://127.0.0.1:8000/ontologie/sparql/")
    else:
        print("\nIl y a un probleme.")
