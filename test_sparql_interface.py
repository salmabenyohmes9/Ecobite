#!/usr/bin/env python3
"""
Test the SPARQL interface directly
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_basic_query():
    """Test basic individual query"""
    print("=== Testing Basic Individual Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Results: {len(results)}")
    
    for row in results:
        individu, nom, poids, taille = row
        poids_val = float(poids)
        taille_val = float(taille)
        imc = poids_val / ((taille_val / 100) ** 2)
        print(f"  {nom}: Poids={poids_val}kg, Taille={taille_val}cm, IMC={imc:.1f}")

def test_subclass_query():
    """Test query including subclasses (Homme, Femme)"""
    print("\n=== Testing Subclass Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Results: {len(results)}")
    
    for row in results:
        individu, nom, poids, taille = row
        poids_val = float(poids)
        taille_val = float(taille)
        imc = poids_val / ((taille_val / 100) ** 2)
        print(f"  {nom}: Poids={poids_val}kg, Taille={taille_val}cm, IMC={imc:.1f}")

def test_all_individuals():
    """Test query for all individuals regardless of label"""
    print("\n=== Testing All Individuals (with optional label) ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        OPTIONAL { ?individu rdfs:label ?nom . }
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Results: {len(results)}")
    
    for row in results:
        individu, nom, poids, taille = row
        poids_val = float(poids)
        taille_val = float(taille)
        imc = poids_val / ((taille_val / 100) ** 2)
        nom_str = str(nom) if nom else str(individu).split('#')[-1]
        print(f"  {nom_str}: Poids={poids_val}kg, Taille={taille_val}cm, IMC={imc:.1f}")

if __name__ == '__main__':
    test_basic_query()
    test_subclass_query()
    test_all_individuals()
