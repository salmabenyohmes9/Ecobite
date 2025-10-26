#!/usr/bin/env python
"""
Test des exports RDF
"""

import os
import sys
import django
from io import StringIO

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph, generate_rdf_xml, generate_turtle, generate_jsonld

def test_rdf_exports():
    """Test de tous les formats d'export RDF"""
    print("Test des exports RDF...")

    try:
        # Créer le graphe
        graph = create_rdf_graph()
        print(f"Graphe RDF: {len(graph)} triples")

        # Test RDF/XML
        print("\n=== RDF/XML ===")
        rdf_xml = generate_rdf_xml()
        print(f"Longueur: {len(rdf_xml)} caractères")
        print("Début:", rdf_xml[:200] + "...")

        # Test Turtle
        print("\n=== TURTLE ===")
        turtle = generate_turtle()
        print(f"Longueur: {len(turtle)} caractères")
        print("Début:", turtle[:200] + "...")

        # Test JSON-LD
        print("\n=== JSON-LD ===")
        jsonld = generate_jsonld()
        print(f"Longueur: {len(str(jsonld))} caractères")
        print("Contenu:", jsonld)

        # Test sérialisation directe du graphe
        print("\n=== SÉRIALISATION GRAPHE ===")

        # RDF/XML
        rdf_output = graph.serialize(format='xml')
        print(f"RDF/XML (graph): {len(rdf_output)} caractères")

        # Turtle
        turtle_output = graph.serialize(format='turtle')
        print(f"Turtle (graph): {len(turtle_output)} caractères")

        # JSON-LD
        jsonld_output = graph.serialize(format='json-ld')
        print(f"JSON-LD (graph): {len(jsonld_output)} caractères")

        # N-Triples
        ntriples_output = graph.serialize(format='ntriples')
        print(f"N-Triples (graph): {len(ntriples_output)} caractères")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test des exports RDF...")
    success = test_rdf_exports()

    if success:
        print("\nSUCCES: Tous les exports RDF fonctionnent correctement!")
    else:
        print("\nERREUR: Problème dans les exports RDF.")
