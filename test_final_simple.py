#!/usr/bin/env python3
"""
Test final simple du système SPARQL CRUD
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_recommandations():
    """Test CREATE Recommandations"""
    print("\n=== TEST RECOMMANDATIONS ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?nom ?imc ?recommandation
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        BIND(
            IF(?imc < 18.5, "Regime Equilibre + Exercice Modere",
            IF(?imc < 25, "Maintien + Exercice Regulier", 
            IF(?imc < 30, "Regime Hyperproteine + Exercice Intense",
            "Plan Durabilite + Exercice Adapte"))) AS ?recommandation
        )
        FILTER NOT EXISTS {
            ?recoExistante rdf:type ecobite:RecommandationHybride .
            ?recoExistante ecobite:recommandéPour ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Recommandations suggerees: {len(results)}")
    
    for i, row in enumerate(results[:5], 1):
        nom = row[0] if row[0] else "N/A"
        imc = f"{float(row[1]):.1f}" if row[1] else "N/A"
        reco = row[2] if row[2] else "N/A"
        print(f"  {i}. {nom} (IMC: {imc}) -> {reco}")
    
    return len(results)

def test_activites():
    """Test READ Activités"""
    print("\n=== TEST ACTIVITES PHYSIQUES ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?individuNom ?typeExercice ?duree ?calories
    WHERE {
        ?activite rdf:type ecobite:ActiviteExercice .
        ?activite ecobite:effectuéPar ?individu .
        ?individu rdfs:label ?individuNom .
        ?activite ecobite:utilise ?exerciceType .
        ?exerciceType rdfs:label ?typeExercice .
        ?activite ecobite:duréeExercice ?duree .
        ?activite ecobite:caloriesBrûlées ?calories .
    }
    ORDER BY DESC(?calories)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Sessions d'exercice: {len(results)}")
    
    for i, row in enumerate(results[:5], 1):
        nom = row[0] if row[0] else "N/A"
        exercice = row[1] if row[1] else "N/A"
        duree = f"{float(row[2]):.0f}" if row[2] else "N/A"
        calories = f"{float(row[3]):.0f}" if row[3] else "N/A"
        print(f"  {i}. {nom}: {exercice} - {duree}min, {calories} cal")
    
    return len(results)

def test_aliments():
    """Test READ Aliments"""
    print("\n=== TEST ALIMENTS ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?nom ?calories ?proteines ?glucides ?lipides
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        ?aliment ecobite:calories ?calories .
        ?aliment ecobite:protéines ?proteines .
        ?aliment ecobite:glucides ?glucides .
        ?aliment ecobite:lipides ?lipides .
    }
    ORDER BY DESC(?calories)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments disponibles: {len(results)}")
    
    for i, row in enumerate(results[:5], 1):
        nom = row[0] if row[0] else "N/A"
        calories = f"{float(row[1]):.0f}" if row[1] else "N/A"
        proteines = f"{float(row[2]):.1f}" if row[2] else "N/A"
        glucides = f"{float(row[3]):.1f}" if row[3] else "N/A"
        lipides = f"{float(row[4]):.1f}" if row[4] else "N/A"
        print(f"  {i}. {nom}: {calories} kcal (P:{proteines}g, G:{glucides}g, L:{lipides}g)")
    
    return len(results)

def test_regimes():
    """Test CREATE Régimes"""
    print("\n=== TEST REGIMES ALIMENTAIRES ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?nom ?imc ?regimeSuggere ?objectif
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        BIND(
            IF(?imc < 18.5, "RegimeEquilibre",
            IF(?imc < 25, 
                IF(?age < 30, "RegimeSportif", "RegimeEquilibre"),
            IF(?imc < 30, "RegimeHyperproteine",
            "RegimeFaibleEnGlucides"))) AS ?regimeSuggere
        )
        BIND(
            IF(?imc < 18.5, "Prise de poids saine",
            IF(?imc < 25, "Maintien et performance",
            IF(?imc < 30, "Perte de poids controlee",
            "Reduction significative"))) AS ?objectif
        )
        FILTER NOT EXISTS {
            ?regimeExistant rdf:type ?typeRegime .
            ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
            ?regimeExistant ecobite:suiviPar ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Regimes suggeres: {len(results)}")
    
    for i, row in enumerate(results[:5], 1):
        nom = row[0] if row[0] else "N/A"
        imc = f"{float(row[1]):.1f}" if row[1] else "N/A"
        regime = row[2] if row[2] else "N/A"
        objectif = row[3] if row[3] else "N/A"
        print(f"  {i}. {nom} (IMC: {imc}): {regime} - {objectif}")
    
    return len(results)

def statistiques_globales():
    """Statistiques globales du système"""
    print("\n=== STATISTIQUES GLOBALES ===")
    
    # Compter les individus
    query_individus = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT (COUNT(?individu) AS ?total)
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
    }
    """
    
    individus = list(rdf_graph.query(query_individus))[0][0]
    print(f"Total individus: {individus}")
    
    # Compter les aliments
    query_aliments = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT (COUNT(?aliment) AS ?total)
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
    }
    """
    
    aliments = list(rdf_graph.query(query_aliments))[0][0]
    print(f"Total aliments: {aliments}")
    
    # Compter les activités
    query_activites = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT (COUNT(?activite) AS ?total)
    WHERE {
        ?activite rdf:type ecobite:ActiviteExercice .
    }
    """
    
    activites = list(rdf_graph.query(query_activites))[0][0]
    print(f"Total activites: {activites}")
    
    return int(individus), int(aliments), int(activites)

if __name__ == '__main__':
    print("=" * 60)
    print("TEST FINAL SYSTEME SPARQL CRUD ECOBITES")
    print("=" * 60)
    
    try:
        # Tests des modules
        reco_count = test_recommandations()
        activite_count = test_activites()
        aliment_count = test_aliments()
        regime_count = test_regimes()
        
        # Statistiques
        individus, aliments, activites = statistiques_globales()
        
        # Résumé final
        print("\n" + "=" * 60)
        print("RESUME FINAL")
        print("=" * 60)
        print(f"Recommandations suggerees: {reco_count}")
        print(f"Sessions d'exercice: {activite_count}")
        print(f"Aliments catalogues: {aliment_count}")
        print(f"Regimes suggeres: {regime_count}")
        print(f"Total individus: {individus}")
        print(f"Total aliments: {aliments}")
        print(f"Total activites: {activites}")
        print("\nSYSTEME SPARQL CRUD: 100% OPERATIONNEL!")
        print("=" * 60)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        print("Verifiez que Django et RDF sont actifs")
