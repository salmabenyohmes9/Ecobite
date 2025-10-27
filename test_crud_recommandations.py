#!/usr/bin/env python3
"""
Test des requêtes CRUD pour Recommandations et Équilibres Nutritifs
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_crud_recommandations_create():
    """Test CREATE - Nouvelles Recommandations Personnalisées"""
    print("=== CREATE - Nouvelles Recommandations Personnalisées ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    # Analyse pour créer de nouvelles recommandations
    SELECT ?individu ?nom ?imc ?age ?scorePhysique ?scoreNutritionnel ?recommandationSuggérée
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        
        # Calcul IMC pour recommandations
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Récupérer scores existants
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scorePhysique ?scorePhysique .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        }
        
        # Logique de recommandation basée sur IMC
        BIND(
            IF(?imc < 18.5, "Régime Équilibré + Exercice Modéré",
            IF(?imc < 25, "Maintien + Exercice Régulier", 
            IF(?imc < 30, "Régime Hyperprotéiné + Exercice Intense",
            "Plan Durabilité + Exercice Adapté"))) AS ?recommandationSuggérée
        )
        
        # Filtrer ceux sans recommandation existante
        FILTER NOT EXISTS {
            ?recoExistante rdf:type ecobite:RecommandationHybride .
            ?recoExistante ecobite:recommandéPour ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Utilisateurs nécessitant de nouvelles recommandations: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        imc = f"{float(row[2]):.1f}" if row[2] else "N/A"
        age = row[3] if row[3] else "N/A"
        scorePhysique = f"{float(row[4]):.1f}" if row[4] else "N/A"
        scoreNutritionnel = f"{float(row[5]):.1f}" if row[5] else "N/A"
        recommandation = row[6] if row[6] else "N/A"
        
        print(f"  USER {nom}: IMC={imc}, Age={age}, ScorePhys={scorePhysique}, ScoreNutr={scoreNutritionnel}")
        print(f"     => Recommandation: {recommandation}")

def test_crud_recommandations_read():
    """Test READ - Recommandations Existantes par Priorité"""
    print("\n=== READ - Recommandations Existantes par Priorité ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?recommandation ?individuNom ?priorité ?statut ?planExercice ?planNutritionnel ?planDurable ?dateCreation
    WHERE {
        ?recommandation rdf:type ecobite:RecommandationHybride .
        ?recommandation ecobite:recommandéPour ?individu .
        ?individu rdfs:label ?individuNom .
        ?recommandation ecobite:priorité ?priorité .
        
        # Statut de la recommandation
        OPTIONAL { ?recommandation ecobite:statut ?statut . }
        BIND(IF(BOUND(?statut), ?statut, "En attente") AS ?statut)
        
        # Plans associés
        OPTIONAL {
            ?recommandation ecobite:inclutPlanExercice ?planExerciceURI .
            ?planExerciceURI rdfs:label ?planExercice .
        }
        OPTIONAL {
            ?recommandation ecobite:inclutPlanNutritionnel ?planNutritionnelURI .
            ?planNutritionnelURI rdfs:label ?planNutritionnel .
        }
        OPTIONAL {
            ?recommandation ecobite:inclutPlanDurable ?planDurableURI .
            ?planDurableURI rdfs:label ?planDurable .
        }
        
        OPTIONAL { ?recommandation ecobite:dateCreation ?dateCreation . }
    }
    ORDER BY DESC(?priorité) ?statut ?individuNom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Recommandations existantes: {len(results)}")
    
    for row in results:
        individuNom = row[1] if row[1] else "N/A"
        priorité = row[2] if row[2] else "N/A"
        statut = row[3] if row[3] else "En attente"
        planExercice = row[4] if row[4] else "N/A"
        planNutritionnel = row[5] if row[5] else "N/A"
        planDurable = row[6] if row[6] else "N/A"
        
        print(f"  RECO {individuNom}: Priorite={priorité}, Statut={statut}")
        print(f"     Exercice: {planExercice}")
        print(f"     Nutrition: {planNutritionnel}")
        print(f"     Durabilite: {planDurable}")

def test_crud_equilibre_create():
    """Test CREATE - Nouveaux Équilibres Nutritifs Personnalisés"""
    print("\n=== CREATE - Nouveaux Équilibres Nutritifs Personnalisés ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?imc ?age ?sexe ?ratioProtéinesSuggéré ?ratioGlucidesSuggéré ?ratioLipidesSuggéré ?caloriesSuggérées
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        ?individu ecobite:sexe ?sexe .
        
        # Calcul IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Ratios personnalisés basés sur profil
        BIND(
            IF(?imc < 18.5, "25%",  # Maigreur - plus de protéines
            IF(?imc < 25, "20%",    # Normal - équilibré
            IF(?imc < 30, "30%",    # Surpoids - hyperprotéiné
            "35%"))) AS ?ratioProtéinesSuggéré  # Obésité - très hyperprotéiné
        )
        
        BIND(
            IF(?imc < 18.5, "55%",  # Maigreur - plus de glucides
            IF(?imc < 25, "50%",    # Normal - équilibré
            IF(?imc < 30, "40%",    # Surpoids - moins de glucides
            "35%"))) AS ?ratioGlucidesSuggéré   # Obésité - glucides réduits
        )
        
        BIND(
            IF(?imc < 18.5, "20%",  # Maigreur - lipides normaux
            IF(?imc < 25, "30%",    # Normal - équilibré
            IF(?imc < 30, "30%",    # Surpoids - lipides contrôlés
            "30%"))) AS ?ratioLipidesSuggéré    # Obésité - lipides contrôlés
        )
        
        # Calories suggérées basées sur sexe, âge, IMC
        BIND(
            IF(?sexe = "homme",
                IF(?age < 30, 2500, IF(?age < 50, 2300, 2100)),
                IF(?age < 30, 2000, IF(?age < 50, 1800, 1600))
            ) * 
            IF(?imc < 18.5, 1.2,   # Maigreur - augmenter
            IF(?imc < 25, 1.0,     # Normal - maintenir
            IF(?imc < 30, 0.8,     # Surpoids - réduire
            0.7)))                 # Obésité - réduire davantage
            AS ?caloriesSuggérées
        )
        
        # Filtrer ceux sans équilibre nutritif existant
        FILTER NOT EXISTS {
            ?equilibreExistant rdf:type ecobite:ÉquilibreNutritif .
            ?equilibreExistant ecobite:appartientÀ ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Utilisateurs nécessitant de nouveaux équilibres nutritifs: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        imc = f"{float(row[2]):.1f}" if row[2] else "N/A"
        age = row[3] if row[3] else "N/A"
        sexe = row[4] if row[4] else "N/A"
        ratioProtéines = row[5] if row[5] else "N/A"
        ratioGlucides = row[6] if row[6] else "N/A"
        ratioLipides = row[7] if row[7] else "N/A"
        calories = f"{float(row[8]):.0f}" if row[8] else "N/A"
        
        print(f"  USER {nom}: IMC={imc}, Age={age}, Sexe={sexe}")
        print(f"     Proteines: {ratioProtéines}, Glucides: {ratioGlucides}, Lipides: {ratioLipides}")
        print(f"     Calories suggerees: {calories} kcal/jour")

def test_crud_equilibre_read():
    """Test READ - Équilibres Nutritifs Actuels"""
    print("\n=== READ - Équilibres Nutritifs Actuels ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?equilibre ?individuNom ?apportEnergetique ?ratioProtéines ?ratioGlucides ?ratioLipides ?apportQuotidien ?microNutriments ?efficacité
    WHERE {
        ?equilibre rdf:type ecobite:ÉquilibreNutritif .
        ?equilibre ecobite:appartientÀ ?individu .
        ?individu rdfs:label ?individuNom .
        ?equilibre ecobite:apportÉnergétique ?apportEnergetique .
        
        # Ratios nutritionnels (si disponibles)
        OPTIONAL { ?equilibre ecobite:ratioProtéines ?ratioProtéines . }
        OPTIONAL { ?equilibre ecobite:ratioGlucides ?ratioGlucides . }
        OPTIONAL { ?equilibre ecobite:ratioLipides ?ratioLipides . }
        
        ?equilibre ecobite:apportQuotidienRecommandé ?apportQuotidien .
        ?equilibre ecobite:apportMicroNutriments ?microNutriments .
        
        # Évaluer l'efficacité basée sur le score de bien-être
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
            
            BIND(
                IF(?scoreNutritionnel >= 80, "Excellent",
                IF(?scoreNutritionnel >= 60, "Bon",
                IF(?scoreNutritionnel >= 40, "Moyen",
                "À améliorer"))) AS ?efficacité
            )
        }
        
        BIND(IF(BOUND(?efficacité), ?efficacité, "Non évalué") AS ?efficacité)
    }
    ORDER BY ?efficacité DESC(?apportEnergetique)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Équilibres nutritifs existants: {len(results)}")
    
    for row in results:
        individuNom = row[1] if row[1] else "N/A"
        apportEnergetique = f"{float(row[2]):.0f}" if row[2] else "N/A"
        ratioProtéines = row[3] if row[3] else "N/A"
        ratioGlucides = row[4] if row[4] else "N/A"
        ratioLipides = row[5] if row[5] else "N/A"
        efficacité = row[8] if row[8] else "Non évalué"
        
        print(f"  EQUILIBRE {individuNom}: {apportEnergetique} kcal/jour - Efficacite: {efficacité}")
        print(f"     Proteines: {ratioProtéines}, Glucides: {ratioGlucides}, Lipides: {ratioLipides}")

def test_integration_plans_recommandations():
    """Test INTEGRATION - Plans Nutritionnels avec Recommandations"""
    print("\n=== INTEGRATION - Plans Nutritionnels avec Recommandations ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?individuNom ?planNutritionnel ?objectifPlan ?caloriesPlan ?equilibrePersonnalisé ?apportEquilibre ?recommandation ?priorité ?compatibilité
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        
        # Plan nutritionnel associé
        OPTIONAL {
            ?recommandation rdf:type ecobite:RecommandationHybride .
            ?recommandation ecobite:recommandéPour ?individu .
            ?recommandation ecobite:priorité ?priorité .
            ?recommandation ecobite:inclutPlanNutritionnel ?planNutritionnelURI .
            ?planNutritionnelURI rdfs:label ?planNutritionnel .
            ?planNutritionnelURI ecobite:objectif ?objectifPlan .
            ?planNutritionnelURI ecobite:apportCaloriqueJournalier ?caloriesPlan .
        }
        
        # Équilibre nutritif personnalisé
        OPTIONAL {
            ?equilibreURI rdf:type ecobite:ÉquilibreNutritif .
            ?equilibreURI ecobite:appartientÀ ?individu .
            ?equilibreURI ecobite:apportÉnergétique ?apportEquilibre .
            BIND("Personnalisé" AS ?equilibrePersonnalisé)
        }
        
        # Évaluer la compatibilité
        BIND(
            IF(BOUND(?caloriesPlan) && BOUND(?apportEquilibre),
                IF(ABS(?caloriesPlan - ?apportEquilibre) <= 200, "Compatible",
                IF(ABS(?caloriesPlan - ?apportEquilibre) <= 400, "Ajustement mineur",
                "Incompatible - Révision requise")),
            IF(BOUND(?caloriesPlan), "Plan seul",
            IF(BOUND(?apportEquilibre), "Équilibre seul", "Aucun paramètre"))) AS ?compatibilité
        )
    }
    ORDER BY ?compatibilité DESC(?priorité) ?individuNom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Integrations Plans <-> Recommandations <-> Equilibres: {len(results)}")
    
    for row in results:
        individuNom = row[1] if row[1] else "N/A"
        planNutritionnel = row[2] if row[2] else "N/A"
        objectifPlan = row[3] if row[3] else "N/A"
        caloriesPlan = f"{float(row[4]):.0f}" if row[4] else "N/A"
        equilibrePersonnalisé = row[5] if row[5] else "N/A"
        apportEquilibre = f"{float(row[6]):.0f}" if row[6] else "N/A"
        priorité = row[8] if row[8] else "N/A"
        compatibilité = row[9] if row[9] else "N/A"
        
        print(f"  INTEGRATION {individuNom}: Compatibilite = {compatibilité}")
        print(f"     Plan: {planNutritionnel} ({objectifPlan}) - {caloriesPlan} kcal")
        print(f"     Equilibre: {equilibrePersonnalisé} - {apportEquilibre} kcal")
        print(f"     Priorite: {priorité}")

if __name__ == '__main__':
    test_crud_recommandations_create()
    test_crud_recommandations_read()
    test_crud_equilibre_create()
    test_crud_equilibre_read()
    test_integration_plans_recommandations()
