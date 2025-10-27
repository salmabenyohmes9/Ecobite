#!/usr/bin/env python3
"""
Test simple sustainability queries
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_sustainability_simple():
    """Test simple sustainability query"""
    print("=== Testing Simple Sustainability Query ===")
    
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
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"FaibleEmpreinteCarbone results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        empreinte = f"{row[2]}kg CO2" if row[2] else "N/A"
        saisonnalite = row[3] if row[3] else "N/A"
        print(f"  {nom}: Empreinte={empreinte}, Saison={saisonnalite}")

def test_seasonal_foods():
    """Test seasonal foods query"""
    print("\n=== Testing Seasonal Foods Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?item ?nom ?empreinte ?saisonnalite
    WHERE {
        ?item rdf:type ecobite:AlimentsDeSaison .
        OPTIONAL { ?item rdfs:label ?nom . }
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"AlimentsDeSaison results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        empreinte = f"{row[2]}kg CO2" if row[2] else "N/A"
        saisonnalite = row[3] if row[3] else "N/A"
        print(f"  {nom}: Empreinte={empreinte}, Saison={saisonnalite}")

def test_combined_sustainability():
    """Test combined sustainability query with UNION"""
    print("\n=== Testing Combined Sustainability Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?item ?nom ?type ?empreinte ?saisonnalite
    WHERE {
        {
            ?item rdf:type ecobite:FaibleEmpreinteCarbone .
            BIND("Faible Empreinte" AS ?type)
        }
        UNION
        {
            ?item rdf:type ecobite:AlimentsDeSaison .
            BIND("Aliments de Saison" AS ?type)
        }
        OPTIONAL { ?item rdfs:label ?nom . }
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    ORDER BY ?type ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Combined sustainability results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        type_name = row[2]
        empreinte = f"{row[3]}kg CO2" if row[3] else "N/A"
        saisonnalite = row[4] if row[4] else "N/A"
        print(f"  {nom} ({type_name}): Empreinte={empreinte}, Saison={saisonnalite}")

if __name__ == '__main__':
    test_sustainability_simple()
    test_seasonal_foods()
    test_combined_sustainability()
