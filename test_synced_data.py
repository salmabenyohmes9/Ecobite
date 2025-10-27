#!/usr/bin/env python3
"""
Test the synced data from Django to RDF
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_durabilite_data():
    """Test durability data from Django"""
    print("=== Testing Durabilité Data (from Django) ===")
    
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
    print(f"Durabilité results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        type_name = row[2]
        empreinte = f"{row[3]}kg CO2" if row[3] else "N/A"
        saisonnalite = row[4] if row[4] else "N/A"
        print(f"  {nom} ({type_name}): Empreinte={empreinte}, Saison={saisonnalite}")

def test_routine_data():
    """Test routine data from Django"""
    print("\n=== Testing Routine Data (from Django) ===")
    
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

def test_all_individuals():
    """Test all individuals including Django ones"""
    print("\n=== Testing All Individuals (Django + Test Data) ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?poids ?taille ?age ?sexe
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        OPTIONAL { ?individu rdfs:label ?nom . }
        OPTIONAL { ?individu ecobite:poids ?poids . }
        OPTIONAL { ?individu ecobite:taille ?taille . }
        OPTIONAL { ?individu ecobite:âge ?age . }
        OPTIONAL { ?individu ecobite:sexe ?sexe . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Individual results: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        poids = row[2] if row[2] else "N/A"
        taille = row[3] if row[3] else "N/A"
        age = row[4] if row[4] else "N/A"
        sexe = row[5] if row[5] else "N/A"
        
        if poids != "N/A" and taille != "N/A":
            imc = float(poids) / ((float(taille) / 100) ** 2)
            print(f"  {nom}: Poids={poids}kg, Taille={taille}cm, IMC={imc:.1f}, Âge={age}, Sexe={sexe}")
        else:
            print(f"  {nom}: Poids={poids}, Taille={taille}, Âge={age}, Sexe={sexe}")

def test_aliments():
    """Test aliments from Django"""
    print("\n=== Testing Aliments (from Django) ===")
    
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
    LIMIT 10
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliment results (top 10): {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else str(row[0]).split('#')[-1]
        calories = row[2] if row[2] else "N/A"
        proteines = row[3] if row[3] else "N/A"
        glucides = row[4] if row[4] else "N/A"
        lipides = row[5] if row[5] else "N/A"
        print(f"  {nom}: Cal={calories}, Prot={proteines}g, Gluc={glucides}g, Lip={lipides}g")

if __name__ == '__main__':
    test_durabilite_data()
    test_routine_data()
    test_all_individuals()
    test_aliments()
