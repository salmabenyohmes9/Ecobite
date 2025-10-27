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

def test_sustainability_query():
    """Test updated sustainability query"""
    print("=== Testing Updated Sustainability Query ===")
    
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
        UNION
        {
            ?item rdf:type ecobite:DurabilitéLifestyle .
            BIND("Durabilité Lifestyle" AS ?type)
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

def test_routine_query():
    """Test updated routine query"""
    print("\n=== Testing Updated Routine Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nom ?duree ?frequence ?jour ?associe
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        OPTIONAL { ?routine rdfs:label ?nom . }
        OPTIONAL { ?routine ecobite:duréeExerciceQuotidien ?duree . }
        OPTIONAL { ?routine ecobite:fréquence ?frequence . }
        OPTIONAL { ?routine ecobite:jourSemaine ?jour . }
        OPTIONAL { ?routine ecobite:associéÀ ?associe . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routine results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        duree = f"{row[2]}min" if row[2] else "N/A"
        frequence = row[3] if row[3] else "N/A"
        jour = row[4] if row[4] else "N/A"
        associe = str(row[5]).split('#')[-1] if row[5] else "N/A"
        print(f"  {nom}: Durée={duree}, Fréquence={frequence}, Jour={jour}, Associé={associe}")

def test_individuals_query():
    """Test updated individuals query"""
    print("\n=== Testing Updated Individuals Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?age ?poids ?taille ?sexe ?objectif
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        OPTIONAL { ?individu rdfs:label ?nom . }
        OPTIONAL { ?individu ecobite:âge ?age . }
        OPTIONAL { ?individu ecobite:poids ?poids . }
        OPTIONAL { ?individu ecobite:taille ?taille . }
        OPTIONAL { ?individu ecobite:sexe ?sexe . }
        OPTIONAL { ?individu ecobite:objectifSanté ?objectif . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Individuals results: {len(results)}")
    
    count = 0
    for row in results:
        if count >= 10:  # Limit to first 10 for readability
            print(f"  ... et {len(results) - 10} autres utilisateurs")
            break
        
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        age = row[2] if row[2] else "N/A"
        poids = row[3] if row[3] else "N/A"
        taille = row[4] if row[4] else "N/A"
        sexe = row[5] if row[5] else "N/A"
        objectif = row[6][:50] + "..." if row[6] and len(str(row[6])) > 50 else (row[6] if row[6] else "N/A")
        
        if poids != "N/A" and taille != "N/A":
            imc = float(poids) / ((float(taille) / 100) ** 2)
            print(f"  {nom}: IMC={imc:.1f}, Âge={age}, Sexe={sexe}")
        else:
            print(f"  {nom}: Âge={age}, Sexe={sexe}")
        
        count += 1

def test_food_query():
    """Test updated food query"""
    print("\n=== Testing Updated Food Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
    WHERE {
        ?aliment rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Aliment .
        OPTIONAL { ?aliment rdfs:label ?nom . }
        OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
    }
    ORDER BY DESC(?calories)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Food results (top 10): {len(results)} total")
    
    for i, row in enumerate(results[:10]):  # Show top 10
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        calories = row[2] if row[2] else "N/A"
        proteines = row[3] if row[3] else "N/A"
        glucides = row[4] if row[4] else "N/A"
        lipides = row[5] if row[5] else "N/A"
        print(f"  {nom}: Cal={calories}, Prot={proteines}g, Gluc={glucides}g, Lip={lipides}g")

if __name__ == '__main__':
    test_sustainability_query()
    test_routine_query()
    test_individuals_query()
    test_food_query()
