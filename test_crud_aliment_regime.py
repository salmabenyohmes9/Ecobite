#!/usr/bin/env python3
"""
Test des requêtes CRUD pour Aliments et Régimes Alimentaires
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_crud_aliment_read():
    """Test READ - Base des Aliments avec Recherche Multi-Critères"""
    print("=== READ - Base des Aliments avec Recherche Multi-Criteres ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides ?densiteNutritionnelle ?categorieNutritionnelle ?utilisationsTotal
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        ?aliment ecobite:calories ?calories .
        ?aliment ecobite:protéines ?proteines .
        ?aliment ecobite:glucides ?glucides .
        ?aliment ecobite:lipides ?lipides .
        
        # Calculer la densité nutritionnelle
        BIND((?proteines + ?glucides + ?lipides) / ?calories * 100 AS ?densiteNutritionnelle)
        
        # Classification nutritionnelle
        BIND(
            IF(?proteines > 15, "Riche en protéines",
            IF(?glucides > 50, "Énergétique (glucides)",
            IF(?lipides > 20, "Riche en lipides",
            IF(?calories < 100, "Faible en calories", "Équilibré")))) AS ?categorieNutritionnelle
        )
        
        # Compter les utilisations dans les régimes
        OPTIONAL {
            SELECT ?aliment (COUNT(?regime) AS ?utilisationsTotal) WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?regime ecobite:inclutAliment ?aliment .
            }
            GROUP BY ?aliment
        }
        
        BIND(IF(BOUND(?utilisationsTotal), ?utilisationsTotal, 0) AS ?utilisationsTotal)
    }
    ORDER BY DESC(?densiteNutritionnelle) ?categorieNutritionnelle
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments dans la base: {len(results)}")
    
    for i, row in enumerate(results[:15], 1):  # Limiter à 15 résultats
        nom = row[1] if row[1] else "N/A"
        calories = f"{float(row[2]):.0f}" if row[2] else "N/A"
        proteines = f"{float(row[3]):.1f}" if row[3] else "N/A"
        glucides = f"{float(row[4]):.1f}" if row[4] else "N/A"
        lipides = f"{float(row[5]):.1f}" if row[5] else "N/A"
        densite = f"{float(row[6]):.1f}" if row[6] else "N/A"
        categorie = row[7] if row[7] else "N/A"
        utilisations = f"{int(row[8])}" if row[8] else "0"
        
        print(f"  {i}. {nom}: {calories} kcal")
        print(f"     P:{proteines}g, G:{glucides}g, L:{lipides}g")
        print(f"     Densite: {densite}, Categorie: {categorie}")
        print(f"     Utilisations: {utilisations}")

def test_crud_aliment_update():
    """Test UPDATE - Mise à Jour Valeurs Nutritionnelles"""
    print("\n=== UPDATE - Mise a Jour Valeurs Nutritionnelles ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?caloriesActuelles ?nouvellesCaloriesSuggerees ?ecartNutritionnel ?actionRequise
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        ?aliment ecobite:calories ?caloriesActuelles .
        ?aliment ecobite:protéines ?proteines .
        ?aliment ecobite:glucides ?glucides .
        ?aliment ecobite:lipides ?lipides .
        
        # Recalcul théorique des calories (4 kcal/g protéines et glucides, 9 kcal/g lipides)
        BIND((?proteines * 4) + (?glucides * 4) + (?lipides * 9) AS ?nouvellesCaloriesSuggerees)
        
        # Calculer l'écart
        BIND(ABS(?caloriesActuelles - ?nouvellesCaloriesSuggerees) AS ?ecartNutritionnel)
        
        # Déterminer l'action requise
        BIND(
            IF(?ecartNutritionnel > 50, "Mise à jour urgente - Écart important",
            IF(?ecartNutritionnel > 20, "Vérification recommandée",
            IF(?ecartNutritionnel > 10, "Ajustement mineur",
            "Valeurs cohérentes"))) AS ?actionRequise
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?actionRequise != "Valeurs cohérentes")
    }
    ORDER BY DESC(?ecartNutritionnel)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments necessitant mise a jour: {len(results)}")
    
    for i, row in enumerate(results[:10], 1):  # Limiter à 10 résultats
        nom = row[1] if row[1] else "N/A"
        caloriesActuelles = f"{float(row[2]):.0f}" if row[2] else "N/A"
        nouvellesCalories = f"{float(row[3]):.0f}" if row[3] else "N/A"
        ecart = f"{float(row[4]):.0f}" if row[4] else "N/A"
        action = row[5] if row[5] else "N/A"
        
        print(f"  {i}. {nom}")
        print(f"     Calories actuelles: {caloriesActuelles} -> Suggerees: {nouvellesCalories}")
        print(f"     Ecart: {ecart} kcal - Action: {action}")

def test_crud_regime_create():
    """Test CREATE - Nouveau Régime Alimentaire Personnalisé"""
    print("\n=== CREATE - Nouveau Regime Alimentaire Personnalise ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?imc ?age ?regimeSuggere ?alimentsRecommandes ?objectifNutritionnel
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        
        # Calcul IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Suggestion de régime basée sur IMC et âge
        BIND(
            IF(?imc < 18.5, "RégimeÉquilibré",
            IF(?imc < 25, 
                IF(?age < 30, "RégimeSportif", "RégimeÉquilibré"),
            IF(?imc < 30, "RégimeHyperprotéiné",
            "RégimeFaibleEnGlucides"))) AS ?regimeSuggere
        )
        
        # Recommandations d'aliments selon le régime
        BIND(
            IF(?regimeSuggere = "RégimeÉquilibré", "Fruits, légumes, céréales complètes",
            IF(?regimeSuggere = "RégimeSportif", "Protéines, glucides complexes, fruits",
            IF(?regimeSuggere = "RégimeHyperprotéiné", "Viandes maigres, poissons, légumineuses",
            "Légumes verts, protéines, lipides sains"))) AS ?alimentsRecommandes
        )
        
        # Objectif nutritionnel
        BIND(
            IF(?imc < 18.5, "Prise de poids saine",
            IF(?imc < 25, "Maintien et performance",
            IF(?imc < 30, "Perte de poids contrôlée",
            "Réduction significative"))) AS ?objectifNutritionnel
        )
        
        # Filtrer ceux sans régime existant
        FILTER NOT EXISTS {
            ?regimeExistant rdf:type ?typeRegime .
            ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
            ?regimeExistant ecobite:suiviPar ?individu .
        }
    }
    ORDER BY DESC(?imc) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Utilisateurs necessitant nouveaux regimes: {len(results)}")
    
    for i, row in enumerate(results[:10], 1):  # Limiter à 10 résultats
        nom = row[1] if row[1] else "N/A"
        imc = f"{float(row[2]):.1f}" if row[2] else "N/A"
        age = row[3] if row[3] else "N/A"
        regime = row[4] if row[4] else "N/A"
        aliments = row[5] if row[5] else "N/A"
        objectif = row[6] if row[6] else "N/A"
        
        print(f"  {i}. {nom} (IMC: {imc}, Age: {age})")
        print(f"     Regime suggere: {regime}")
        print(f"     Aliments: {aliments}")
        print(f"     Objectif: {objectif}")

def test_crud_regime_read():
    """Test READ - Régimes et Préférences Alimentaires"""
    print("\n=== READ - Regimes et Preferences Alimentaires ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?regime ?typeRegime ?individuNom ?dateDebut ?alimentsInclus ?objectif ?efficacite
    WHERE {
        ?regime rdf:type ?typeRegime .
        ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
        ?regime ecobite:suiviPar ?individu .
        ?individu rdfs:label ?individuNom .
        
        OPTIONAL { ?regime ecobite:dateDebut ?dateDebut . }
        OPTIONAL { ?regime ecobite:objectif ?objectif . }
        
        # Compter les aliments inclus
        OPTIONAL {
            SELECT ?regime (COUNT(?aliment) AS ?alimentsInclus) WHERE {
                ?regime ecobite:inclutAliment ?aliment .
            }
            GROUP BY ?regime
        }
        
        BIND(IF(BOUND(?alimentsInclus), ?alimentsInclus, 0) AS ?alimentsInclus)
        
        # Évaluer l'efficacité basée sur le score nutritionnel
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
            
            BIND(
                IF(?scoreNutritionnel >= 80, "Très efficace",
                IF(?scoreNutritionnel >= 60, "Efficace",
                IF(?scoreNutritionnel >= 40, "Modérément efficace",
                "À améliorer"))) AS ?efficacite
            )
        }
        
        BIND(IF(BOUND(?efficacite), ?efficacite, "Non évalué") AS ?efficacite)
    }
    ORDER BY ?typeRegime ?individuNom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Regimes existants: {len(results)}")
    
    for i, row in enumerate(results, 1):
        typeRegime = row[1] if row[1] else "N/A"
        individuNom = row[2] if row[2] else "N/A"
        dateDebut = row[3] if row[3] else "N/A"
        alimentsInclus = f"{int(row[4])}" if row[4] else "0"
        objectif = row[5] if row[5] else "N/A"
        efficacite = row[6] if row[6] else "Non évalué"
        
        print(f"  {i}. {individuNom}: {typeRegime}")
        print(f"     Date debut: {dateDebut}, Aliments: {alimentsInclus}")
        print(f"     Objectif: {objectif}, Efficacite: {efficacite}")

def test_alimentation_statistiques():
    """Test STATISTIQUES - Module Alimentation Complètes"""
    print("\n=== STATISTIQUES - Module Alimentation Completes ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?statistique ?valeur ?details
    WHERE {
        {
            # Total des aliments
            SELECT ("Aliments disponibles" AS ?statistique) (COUNT(?aliment) AS ?valeur) ("Base alimentaire complète" AS ?details) WHERE {
                ?aliment rdf:type ecobite:Aliment .
            }
        }
        UNION
        {
            # Régimes actifs
            SELECT ("Régimes actifs" AS ?statistique) (COUNT(?regime) AS ?valeur) ("Tous types confondus" AS ?details) WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
            }
        }
        UNION
        {
            # Utilisateurs avec régime
            SELECT ("Utilisateurs avec régime" AS ?statistique) (COUNT(DISTINCT ?individu) AS ?valeur) ("Suivi nutritionnel" AS ?details) WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?regime ecobite:suiviPar ?individu .
            }
        }
        UNION
        {
            # Calories moyennes des aliments
            SELECT ("Calories moyennes" AS ?statistique) (ROUND(AVG(?calories)) AS ?valeur) ("Par aliment dans la base" AS ?details) WHERE {
                ?aliment rdf:type ecobite:Aliment .
                ?aliment ecobite:calories ?calories .
            }
        }
    }
    ORDER BY ?statistique
    """
    
    results = list(rdf_graph.query(query))
    print(f"Statistiques du module alimentation:")
    
    for row in results:
        statistique = row[0] if row[0] else "N/A"
        valeur = f"{int(row[1])}" if row[1] else "0"
        details = row[2] if row[2] else "N/A"
        
        print(f"  STAT: {statistique} = {valeur}")
        print(f"     Details: {details}")

if __name__ == '__main__':
    test_crud_aliment_read()
    test_crud_aliment_update()
    test_crud_regime_create()
    test_crud_regime_read()
    test_alimentation_statistiques()
