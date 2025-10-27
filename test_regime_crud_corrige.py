#!/usr/bin/env python3
"""
Test des requêtes CRUD RÉGIME corrigées
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_regime_read_corrige():
    """Test READ - Régimes et Préférences Alimentaires"""
    print("=== READ - REGIMES ET PREFERENCES ALIMENTAIRES ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?imc ?age ?regimeRecommande ?typeRegime ?efficacitePrevisionnelle ?prioriteAssignation
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        ?individu ecobite:sexe ?sexe .
        
        # Calcul IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Recommandation de régime selon profil
        BIND(
            IF(?imc < 18.5, "Régime Équilibré Enrichi",
            IF(?imc < 25, 
                IF(?age < 30, "Régime Sportif", "Régime Méditerranéen"),
            IF(?imc < 30, "Régime Hyperprotéiné",
            "Régime Faible en Glucides"))) AS ?regimeRecommande
        )
        
        # Type de régime
        BIND(
            IF(?regimeRecommande = "Régime Équilibré Enrichi", "equilibre",
            IF(?regimeRecommande = "Régime Sportif", "sportif",
            IF(?regimeRecommande = "Régime Méditerranéen", "mediterraneen",
            IF(?regimeRecommande = "Régime Hyperprotéiné", "hyperproteine",
            "low_carb")))) AS ?typeRegime
        )
        
        # Efficacité prévisionnelle
        BIND(
            IF(?imc > 30, "Très efficace - Perte rapide attendue",
            IF(?imc > 25, "Efficace - Perte progressive",
            IF(?imc < 18.5, "Efficace - Prise de poids saine",
            "Maintien - Stabilisation"))) AS ?efficacitePrevisionnelle
        )
        
        # Priorité d'assignation
        BIND(
            IF(?imc > 35, "Urgente - Obésité sévère",
            IF(?imc > 30, "Haute - Obésité",
            IF(?imc > 25, "Moyenne - Surpoids",
            IF(?imc < 18.5, "Haute - Maigreur",
            "Faible - Poids normal")))) AS ?prioriteAssignation
        )
    }
    ORDER BY DESC(?imc) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Régimes recommandés: {len(results)}")
    
    # Grouper par priorité
    urgente = []
    haute = []
    moyenne = []
    faible = []
    
    for row in results:
        nom = row[0] if row[0] else "N/A"
        imc = f"{float(row[1]):.1f}" if row[1] else "N/A"
        age = row[2] if row[2] else "N/A"
        regime = row[3] if row[3] else "N/A"
        type_regime = row[4] if row[4] else "N/A"
        efficacite = row[5] if row[5] else "N/A"
        priorite = row[6] if row[6] else "N/A"
        
        if "Urgente" in priorite:
            urgente.append((nom, imc, age, regime, efficacite))
        elif "Haute" in priorite:
            haute.append((nom, imc, age, regime, efficacite))
        elif "Moyenne" in priorite:
            moyenne.append((nom, imc, age, regime, efficacite))
        else:
            faible.append((nom, imc, age, regime, efficacite))
    
    print(f"\nPRIORITE URGENTE ({len(urgente)}):")
    for nom, imc, age, regime, efficacite in urgente:
        print(f"  - {nom} (IMC: {imc}, {age} ans): {regime}")
        print(f"    Efficacité: {efficacite}")
    
    print(f"\nPRIORITE HAUTE ({len(haute)}):")
    for nom, imc, age, regime, efficacite in haute[:5]:
        print(f"  - {nom} (IMC: {imc}, {age} ans): {regime}")
        print(f"    Efficacité: {efficacite}")
    
    print(f"\nPRIORITE MOYENNE ({len(moyenne)}):")
    for nom, imc, age, regime, efficacite in moyenne[:5]:
        print(f"  - {nom} (IMC: {imc}, {age} ans): {regime}")
        print(f"    Efficacité: {efficacite}")
    
    return len(results)

def test_regime_update_corrige():
    """Test UPDATE - Ajustement Régimes selon Évolution"""
    print("\n=== UPDATE - AJUSTEMENT REGIMES SELON EVOLUTION ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?imcActuel ?scoreNutritionnel ?regimeActuelSuggere ?nouveauRegimeSuggere ?ajustementRequis ?raisonChangement
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        
        # IMC actuel
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
        
        # Score nutritionnel actuel
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        }
        
        BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
        
        # Régime actuellement suggéré (baseline)
        BIND(
            IF(?imcActuel < 18.5, "Régime Équilibré",
            IF(?imcActuel < 25, "Régime Méditerranéen",
            IF(?imcActuel < 30, "Régime Hyperprotéiné",
            "Régime Faible en Glucides"))) AS ?regimeActuelSuggere
        )
        
        # Nouveau régime selon évolution du score
        BIND(
            IF(?scoreNutritionnel < 40, 
                IF(?imcActuel > 25, "Régime Strict Hyperprotéiné", "Régime Équilibré Renforcé"),
            IF(?scoreNutritionnel > 80,
                IF(?age < 30, "Régime Sportif Performance", "Régime Méditerranéen Plus"),
            ?regimeActuelSuggere)) AS ?nouveauRegimeSuggere
        )
        
        # Déterminer si ajustement requis
        BIND(
            IF(?regimeActuelSuggere != ?nouveauRegimeSuggere, 
                CONCAT("Changer vers ", ?nouveauRegimeSuggere),
            IF(?scoreNutritionnel < 60, "Optimiser apports nutritionnels",
            IF(?scoreNutritionnel > 80, "Maintenir et affiner",
            "Régime adapté"))) AS ?ajustementRequis
        )
        
        # Raison du changement
        BIND(
            IF(?scoreNutritionnel < 40, "Score nutritionnel faible - Régime plus strict",
            IF(?scoreNutritionnel > 80, "Excellents résultats - Optimisation performance",
            IF(?imcActuel > 30, "IMC élevé - Intensification nécessaire",
            "Ajustement selon évolution"))) AS ?raisonChangement
        )
        
        # Filtrer seulement ceux nécessitant des ajustements
        FILTER(?ajustementRequis != "Régime adapté")
    }
    ORDER BY DESC(?imcActuel) ?scoreNutritionnel
    """
    
    results = list(rdf_graph.query(query))
    print(f"Utilisateurs nécessitant ajustements: {len(results)}")
    
    for i, row in enumerate(results[:10], 1):
        nom = row[0] if row[0] else "N/A"
        imc = f"{float(row[1]):.1f}" if row[1] else "N/A"
        score = f"{float(row[2]):.0f}" if row[2] else "50"
        regime_actuel = row[3] if row[3] else "N/A"
        nouveau_regime = row[4] if row[4] else "N/A"
        ajustement = row[5] if row[5] else "N/A"
        raison = row[6] if row[6] else "N/A"
        
        print(f"  {i}. {nom} (IMC: {imc}, Score: {score})")
        print(f"     Actuel: {regime_actuel}")
        print(f"     Nouveau: {nouveau_regime}")
        print(f"     Action: {ajustement}")
        print(f"     Raison: {raison}")
        print()
    
    return len(results)

def test_regime_delete_corrige():
    """Test DELETE - Régimes Obsolètes ou Inadaptés"""
    print("\n=== DELETE - REGIMES OBSOLETES OU INADAPTES ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?imcActuel ?scoreNutritionnel ?regimeActuel ?raisonSuppression ?actionRecommandee ?urgence
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        
        # IMC actuel
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
        
        # Score nutritionnel
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        }
        
        BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
        
        # Régime actuellement suggéré
        BIND(
            IF(?imcActuel < 18.5, "Régime Équilibré",
            IF(?imcActuel < 25, "Régime Méditerranéen",
            IF(?imcActuel < 30, "Régime Hyperprotéiné",
            "Régime Faible en Glucides"))) AS ?regimeActuel
        )
        
        # Critères de suppression/révision
        BIND(
            IF(?scoreNutritionnel < 25, "Score critique - Régime inefficace",
            IF(?scoreNutritionnel < 35 && ?imcActuel > 30, "Obésité + Score faible - Régime inadapté",
            IF(?scoreNutritionnel < 40 && ?imcActuel < 18.5, "Maigreur + Score faible - Régime dangereux",
            IF(?imcActuel > 40, "Obésité morbide - Régime médical requis",
            IF(?imcActuel < 16, "Maigreur extrême - Suivi médical requis",
            "Régime approprié"))))) AS ?raisonSuppression
        )
        
        # Action recommandée
        BIND(
            IF(?raisonSuppression = "Score critique - Régime inefficace", "Changer immédiatement de régime",
            IF(?raisonSuppression = "Obésité morbide - Régime médical requis", "Consultation médicale urgente",
            IF(?raisonSuppression = "Maigreur extrême - Suivi médical requis", "Suivi médical spécialisé",
            IF(?raisonSuppression != "Régime approprié", "Révision et adaptation requises",
            "Maintenir régime actuel")))) AS ?actionRecommandee
        )
        
        # Niveau d'urgence
        BIND(
            IF(?imcActuel > 40 || ?imcActuel < 16, "URGENTE",
            IF(?scoreNutritionnel < 25, "HAUTE",
            IF(?scoreNutritionnel < 35, "MOYENNE",
            "FAIBLE"))) AS ?urgence
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?raisonSuppression != "Régime approprié")
    }
    ORDER BY ?urgence DESC(?imcActuel) ?scoreNutritionnel
    """
    
    results = list(rdf_graph.query(query))
    print(f"Régimes nécessitant révision/suppression: {len(results)}")
    
    if len(results) == 0:
        print("EXCELLENT! Tous les régimes sont appropriés pour vos utilisateurs.")
        print("Aucune suppression ou révision urgente nécessaire.")
    else:
        for i, row in enumerate(results, 1):
            nom = row[0] if row[0] else "N/A"
            imc = f"{float(row[1]):.1f}" if row[1] else "N/A"
            score = f"{float(row[2]):.0f}" if row[2] else "50"
            regime = row[3] if row[3] else "N/A"
            raison = row[4] if row[4] else "N/A"
            action = row[5] if row[5] else "N/A"
            urgence = row[6] if row[6] else "N/A"
            
            print(f"  {i}. {nom} (IMC: {imc}, Score: {score}) - URGENCE: {urgence}")
            print(f"     Régime actuel: {regime}")
            print(f"     Problème: {raison}")
            print(f"     Action: {action}")
            print()
    
    return len(results)

if __name__ == '__main__':
    print("=" * 70)
    print("TEST REQUETES CRUD REGIME CORRIGEES")
    print("=" * 70)
    
    try:
        read_count = test_regime_read_corrige()
        update_count = test_regime_update_corrige()
        delete_count = test_regime_delete_corrige()
        
        print("\n" + "=" * 70)
        print("RESUME FINAL")
        print("=" * 70)
        print(f"READ - Régimes recommandés: {read_count}")
        print(f"UPDATE - Ajustements nécessaires: {update_count}")
        print(f"DELETE - Révisions nécessaires: {delete_count}")
        print("\nTOUTES LES REQUETES CRUD REGIME FONCTIONNENT MAINTENANT!")
        print("=" * 70)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
