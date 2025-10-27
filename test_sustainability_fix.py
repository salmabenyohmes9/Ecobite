#!/usr/bin/env python3
"""
Test and fix sustainability queries
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_sustainability_direct():
    """Test direct sustainability query"""
    print("=== Testing Direct Sustainability Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?item ?nom ?empreinte ?saisonnalite
    WHERE {
        ?item rdf:type ecobite:FaibleEmpreinteCarbone .
        OPTIONAL { ?item rdfs:label ?nom . }
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    UNION
    {
        ?item rdf:type ecobite:AlimentsDeSaison .
        OPTIONAL { ?item rdfs:label ?nom . }
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Direct sustainability results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        empreinte = f"{row[2]}kg CO2" if row[2] else "N/A"
        saisonnalite = row[3] if row[3] else "N/A"
        print(f"  {nom}: Empreinte={empreinte}, Saison={saisonnalite}")

def test_all_sustainability_classes():
    """Find all sustainability-related classes and instances"""
    print("\n=== Finding All Sustainability Data ===")
    
    # Find all DurabilitéLifestyle subclasses
    query1 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?class ?label
    WHERE {
        ?class rdfs:subClassOf ecobite:DurabilitéLifestyle .
        OPTIONAL { ?class rdfs:label ?label . }
    }
    """
    
    classes = list(rdf_graph.query(query1))
    print(f"DurabilitéLifestyle subclasses: {len(classes)}")
    for cls in classes:
        label = cls[1] if cls[1] else str(cls[0]).split('#')[-1]
        print(f"  Class: {label}")
    
    # Find all instances of these classes
    query2 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?item ?type ?nom ?empreinte ?saisonnalite
    WHERE {
        {
            ?item rdf:type ecobite:FaibleEmpreinteCarbone .
            BIND(ecobite:FaibleEmpreinteCarbone AS ?type)
        }
        UNION
        {
            ?item rdf:type ecobite:AlimentsDeSaison .
            BIND(ecobite:AlimentsDeSaison AS ?type)
        }
        OPTIONAL { ?item rdfs:label ?nom . }
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    ORDER BY ?type ?nom
    """
    
    results = list(rdf_graph.query(query2))
    print(f"\nSustainability instances: {len(results)}")
    
    for row in results:
        nom = row[2] if row[2] else str(row[0]).split('#')[-1]
        type_name = str(row[1]).split('#')[-1]
        empreinte = f"{row[3]}kg CO2" if row[3] else "N/A"
        saisonnalite = row[4] if row[4] else "N/A"
        print(f"  {nom} ({type_name}): Empreinte={empreinte}, Saison={saisonnalite}")

if __name__ == '__main__':
    test_sustainability_direct()
    test_all_sustainability_classes()
