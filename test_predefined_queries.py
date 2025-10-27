#!/usr/bin/env python3
"""
Test the updated predefined queries
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_routine_query():
    """Test routine quotidienne query"""
    print("=== Testing Routine Quotidienne Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nom ?reveil ?coucher ?repas ?exercice
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        OPTIONAL { ?routine rdfs:label ?nom . }
        OPTIONAL { ?routine ecobite:heureRéveil ?reveil . }
        OPTIONAL { ?routine ecobite:heureCoucher ?coucher . }
        OPTIONAL { ?routine ecobite:nombreRepas ?repas . }
        OPTIONAL { ?routine ecobite:duréeExerciceQuotidien ?exercice . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routine results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        reveil = row[2] if row[2] else "N/A"
        coucher = row[3] if row[3] else "N/A"
        repas = row[4] if row[4] else "N/A"
        exercice = f"{row[5]}min" if row[5] else "N/A"
        print(f"  {nom}: Réveil={reveil}, Coucher={coucher}, Repas={repas}, Exercice={exercice}")

def test_sustainability_query():
    """Test aspects de durabilité query"""
    print("\n=== Testing Aspects de Durabilité Query ===")
    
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
    print(f"Sustainability results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        type_name = row[2]
        empreinte = f"{row[3]}kg CO2" if row[3] else "N/A"
        saisonnalite = row[4] if row[4] else "N/A"
        print(f"  {nom} ({type_name}): Empreinte={empreinte}, Saison={saisonnalite}")

def test_individuals_query():
    """Test individuals query to make sure it still works"""
    print("\n=== Testing Individuals Query ===")
    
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
    print(f"Individuals results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        poids = row[2]
        taille = row[3]
        imc = float(poids) / ((float(taille) / 100) ** 2)
        print(f"  {nom}: Poids={poids}kg, Taille={taille}cm, IMC={imc:.1f}")

if __name__ == '__main__':
    test_routine_query()
    test_sustainability_query()
    test_individuals_query()
