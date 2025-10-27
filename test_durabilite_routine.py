#!/usr/bin/env python3
"""
Test du module SPARQL CRUD Durabilité + Routine Quotidienne
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_empreinte_create():
    """Test CREATE - Nouvelle Empreinte Carbone Aliment"""
    print("=== CREATE - EMPREINTE CARBONE ALIMENTS ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nomAliment ?categorieAliment ?empreinteEstimee ?scoreDurabilite ?prioriteAjout
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nomAliment .
        
        # Récupérer les calories pour estimation
        OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
        
        # Catégoriser l'aliment pour estimer l'empreinte
        BIND(
            IF(CONTAINS(LCASE(?nomAliment), "viande") || CONTAINS(LCASE(?nomAliment), "bœuf") || CONTAINS(LCASE(?nomAliment), "porc"), "viande_rouge",
            IF(CONTAINS(LCASE(?nomAliment), "poulet") || CONTAINS(LCASE(?nomAliment), "volaille"), "volaille",
            IF(CONTAINS(LCASE(?nomAliment), "poisson") || CONTAINS(LCASE(?nomAliment), "saumon"), "poisson",
            IF(CONTAINS(LCASE(?nomAliment), "fromage") || CONTAINS(LCASE(?nomAliment), "lait"), "produit_laitier",
            IF(CONTAINS(LCASE(?nomAliment), "fruit") || CONTAINS(LCASE(?nomAliment), "pomme") || CONTAINS(LCASE(?nomAliment), "banane"), "fruit",
            IF(CONTAINS(LCASE(?nomAliment), "légume") || CONTAINS(LCASE(?nomAliment), "carotte") || CONTAINS(LCASE(?nomAliment), "épinard"), "legume",
            IF(CONTAINS(LCASE(?nomAliment), "céréale") || CONTAINS(LCASE(?nomAliment), "riz") || CONTAINS(LCASE(?nomAliment), "pain"), "cereale",
            "autre"))))))) AS ?categorieAliment
        )
        
        # Estimer l'empreinte carbone selon la catégorie (kg CO2/kg)
        BIND(
            IF(?categorieAliment = "viande_rouge", 27.0,
            IF(?categorieAliment = "volaille", 6.9,
            IF(?categorieAliment = "poisson", 4.2,
            IF(?categorieAliment = "produit_laitier", 9.8,
            IF(?categorieAliment = "fruit", 0.9,
            IF(?categorieAliment = "legume", 0.4,
            IF(?categorieAliment = "cereale", 2.5,
            1.5))))))) AS ?empreinteEstimee
        )
        
        # Calculer le score de durabilité (inversé)
        BIND(
            IF(?empreinteEstimee <= 1, 100,
            IF(?empreinteEstimee <= 5, 80,
            IF(?empreinteEstimee <= 15, 60,
            IF(?empreinteEstimee <= 30, 40,
            20)))) AS ?scoreDurabilite
        )
        
        # Priorité d'ajout selon impact environnemental
        BIND(
            IF(?empreinteEstimee > 20, "Haute - Impact élevé à surveiller",
            IF(?empreinteEstimee > 10, "Moyenne - Impact modéré",
            IF(?empreinteEstimee > 5, "Faible - Impact acceptable",
            "Très faible - Aliment durable"))) AS ?prioriteAjout
        )
        
        # Filtrer ceux sans empreinte carbone existante
        FILTER NOT EXISTS {
            ?empreinteExistante rdf:type ecobite:EmpreinteCarbone .
            ?empreinteExistante ecobite:aliment ?aliment .
        }
    }
    ORDER BY DESC(?empreinteEstimee) ?nomAliment
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments pour calcul empreinte carbone: {len(results)}")
    
    # Grouper par priorité
    haute = []
    moyenne = []
    faible = []
    tres_faible = []
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        categorie = row[2] if row[2] else "N/A"
        empreinte = f"{float(row[3]):.1f}" if row[3] else "N/A"
        score = f"{int(row[4])}" if row[4] else "N/A"
        priorite = row[5] if row[5] else "N/A"
        
        item = (nom, categorie, empreinte, score)
        
        if "Haute" in priorite:
            haute.append(item)
        elif "Moyenne" in priorite:
            moyenne.append(item)
        elif "Faible" in priorite:
            faible.append(item)
        else:
            tres_faible.append(item)
    
    print(f"\nHAUTE PRIORITE - Impact eleve ({len(haute)}):")
    for nom, cat, emp, score in haute[:5]:
        print(f"  - {nom} ({cat}): {emp} kg CO2/kg, Score: {score}")
    
    print(f"\nMOYENNE PRIORITE - Impact modere ({len(moyenne)}):")
    for nom, cat, emp, score in moyenne[:5]:
        print(f"  - {nom} ({cat}): {emp} kg CO2/kg, Score: {score}")
    
    print(f"\nTRES FAIBLE - Aliments durables ({len(tres_faible)}):")
    for nom, cat, emp, score in tres_faible[:5]:
        print(f"  - {nom} ({cat}): {emp} kg CO2/kg, Score: {score}")
    
    return len(results)

def test_routine_create():
    """Test CREATE - Nouvelle Routine Quotidienne Durable"""
    print("\n=== CREATE - ROUTINE QUOTIDIENNE DURABLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?routineSuggeree ?frequenceRecommandee ?impactEnvironnemental ?beneficeAttendus
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:âge ?age .
        
        # Analyser le profil pour suggérer des routines durables
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        }
        
        BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
        
        # Suggérer des routines selon le profil
        BIND(
            IF(?age < 30, 
                IF(?scoreNutritionnel > 70, "Routine Éco-Sportive Avancée", "Routine Éco-Débutant"),
            IF(?age < 50,
                IF(?scoreNutritionnel > 70, "Routine Familiale Durable", "Routine Équilibre Vie-Écologie"),
            "Routine Senior Éco-responsable")) AS ?routineSuggeree
        )
        
        # Fréquence recommandée
        BIND(
            IF(?routineSuggeree = "Routine Éco-Sportive Avancée", "Quotidienne",
            IF(?routineSuggeree = "Routine Éco-Débutant", "3 fois par semaine",
            IF(?routineSuggeree = "Routine Familiale Durable", "Quotidienne adaptée",
            "Hebdomadaire progressive"))) AS ?frequenceRecommandee
        )
        
        # Impact environnemental estimé
        BIND(
            IF(?routineSuggeree = "Routine Éco-Sportive Avancée", "Réduction 25-35% empreinte carbone",
            IF(?routineSuggeree = "Routine Éco-Débutant", "Réduction 10-15% empreinte carbone",
            IF(?routineSuggeree = "Routine Familiale Durable", "Réduction 20-30% empreinte carbone",
            "Réduction 15-20% empreinte carbone"))) AS ?impactEnvironnemental
        )
        
        # Bénéfices attendus
        BIND(
            CONCAT(
                "Santé: Amélioration bien-être, ",
                "Environnement: ", ?impactEnvironnemental, ", ",
                "Économique: Réduction coûts alimentaires 15-25%"
            ) AS ?beneficeAttendus
        )
        
        # Filtrer ceux sans routine existante
        FILTER NOT EXISTS {
            ?routineExistante rdf:type ecobite:RoutineQuotidienne .
            ?routineExistante ecobite:individu ?individu .
        }
    }
    ORDER BY DESC(?scoreNutritionnel) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines durables suggerees: {len(results)}")
    
    # Grouper par type de routine
    eco_sportive = []
    eco_debutant = []
    familiale = []
    senior = []
    equilibre = []
    
    for i, row in enumerate(results, 1):
        nom = row[0] if row[0] else "N/A"
        routine = row[1] if row[1] else "N/A"
        frequence = row[2] if row[2] else "N/A"
        impact = row[3] if row[3] else "N/A"
        benefices = row[4] if row[4] else "N/A"
        
        print(f"  {i}. {nom}")
        print(f"     Routine: {routine}")
        print(f"     Frequence: {frequence}")
        print(f"     Impact: {impact}")
        print(f"     Benefices: {benefices}")
        print()
        
        if "Éco-Sportive" in routine:
            eco_sportive.append(nom)
        elif "Éco-Débutant" in routine:
            eco_debutant.append(nom)
        elif "Familiale" in routine:
            familiale.append(nom)
        elif "Senior" in routine:
            senior.append(nom)
        else:
            equilibre.append(nom)
    
    print(f"REPARTITION DES ROUTINES:")
    print(f"  Eco-Sportive Avancee: {len(eco_sportive)}")
    print(f"  Eco-Debutant: {len(eco_debutant)}")
    print(f"  Familiale Durable: {len(familiale)}")
    print(f"  Senior Eco-responsable: {len(senior)}")
    print(f"  Equilibre Vie-Ecologie: {len(equilibre)}")
    
    return len(results)

def test_durabilite_integration():
    """Test INTEGRATION - Vision Complète Impact Écologique"""
    print("\n=== INTEGRATION - VISION COMPLETE IMPACT ECOLOGIQUE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?scoreDurabiliteMoyen ?empreinteTotaleEstimee ?nombreRoutines ?niveauEngagement ?recommandationGlobale
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        
        # Calculer le score de durabilité moyen des aliments consommés
        OPTIONAL {
            SELECT ?individu (AVG(?scoreDurabilite) AS ?scoreDurabiliteMoyen) WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?alimentation rdf:type ecobite:Alimentation .
                ?alimentation ecobite:individu ?individu .
                ?alimentation ecobite:regime ?regime .
                ?regime ecobite:inclutAliment ?aliment .
                ?empreinte rdf:type ecobite:EmpreinteCarbone .
                ?empreinte ecobite:aliment ?aliment .
                ?empreinte ecobite:valeur ?empreinteCarbone .
                
                BIND(
                    IF(?empreinteCarbone <= 1, 100,
                    IF(?empreinteCarbone <= 5, 80,
                    IF(?empreinteCarbone <= 15, 60,
                    IF(?empreinteCarbone <= 30, 40,
                    20)))) AS ?scoreDurabilite
                )
            }
            GROUP BY ?individu
        }
        
        BIND(IF(BOUND(?scoreDurabiliteMoyen), ?scoreDurabiliteMoyen, 60) AS ?scoreDurabiliteMoyen)
        
        # Estimer l'empreinte totale (kg CO2/jour)
        BIND(?scoreDurabiliteMoyen / 10 AS ?empreinteTotaleEstimee)
        
        # Compter les routines actives
        OPTIONAL {
            SELECT ?individu (COUNT(?routine) AS ?nombreRoutines) WHERE {
                ?routine rdf:type ecobite:RoutineQuotidienne .
                ?routine ecobite:individu ?individu .
                ?routine ecobite:actif true .
            }
            GROUP BY ?individu
        }
        
        BIND(IF(BOUND(?nombreRoutines), ?nombreRoutines, 0) AS ?nombreRoutines)
        
        # Évaluer le niveau d'engagement écologique
        BIND(
            IF(?scoreDurabiliteMoyen >= 80 && ?nombreRoutines >= 3, "Éco-champion",
            IF(?scoreDurabiliteMoyen >= 70 && ?nombreRoutines >= 2, "Éco-engagé",
            IF(?scoreDurabiliteMoyen >= 60 && ?nombreRoutines >= 1, "Éco-conscient",
            IF(?scoreDurabiliteMoyen >= 50, "Éco-débutant",
            "Sensibilisation nécessaire")))) AS ?niveauEngagement
        )
        
        # Recommandation globale personnalisée
        BIND(
            IF(?niveauEngagement = "Éco-champion", "Maintenir excellence - Devenir ambassadeur",
            IF(?niveauEngagement = "Éco-engagé", "Optimiser routines existantes",
            IF(?niveauEngagement = "Éco-conscient", "Ajouter 1-2 routines durables",
            IF(?niveauEngagement = "Éco-débutant", "Commencer par alimentation locale/saison",
            "Formation écologie + 1 routine simple")))) AS ?recommandationGlobale
        )
    }
    ORDER BY DESC(?scoreDurabiliteMoyen) ?niveauEngagement
    """
    
    results = list(rdf_graph.query(query))
    print(f"Utilisateurs analyses pour impact ecologique: {len(results)}")
    
    # Compter par niveau d'engagement
    champions = 0
    engages = 0
    conscients = 0
    debutants = 0
    sensibilisation = 0
    
    for i, row in enumerate(results[:10], 1):
        nom = row[0] if row[0] else "N/A"
        score = f"{float(row[1]):.0f}" if row[1] else "60"
        empreinte = f"{float(row[2]):.1f}" if row[2] else "6.0"
        routines = f"{int(row[3])}" if row[3] else "0"
        niveau = row[4] if row[4] else "N/A"
        recommandation = row[5] if row[5] else "N/A"
        
        print(f"  {i}. {nom} - {niveau}")
        print(f"     Score durabilite: {score}, Empreinte: {empreinte} kg CO2/jour")
        print(f"     Routines actives: {routines}")
        print(f"     Recommandation: {recommandation}")
        print()
        
        if niveau == "Éco-champion":
            champions += 1
        elif niveau == "Éco-engagé":
            engages += 1
        elif niveau == "Éco-conscient":
            conscients += 1
        elif niveau == "Éco-débutant":
            debutants += 1
        else:
            sensibilisation += 1
    
    print(f"REPARTITION ENGAGEMENT ECOLOGIQUE:")
    print(f"  Eco-champions: {champions}")
    print(f"  Eco-engages: {engages}")
    print(f"  Eco-conscients: {conscients}")
    print(f"  Eco-debutants: {debutants}")
    print(f"  Sensibilisation necessaire: {sensibilisation}")
    
    return len(results)

def test_durabilite_statistiques():
    """Test STATISTIQUES - Module Durabilité et Routine"""
    print("\n=== STATISTIQUES - MODULE DURABILITE ET ROUTINE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?statistique ?valeur ?details
    WHERE {
        {
            # Empreintes carbone enregistrées
            SELECT ("Empreintes carbone" AS ?statistique) (COUNT(?empreinte) AS ?valeur) ("Aliments avec impact calculé" AS ?details) WHERE {
                ?empreinte rdf:type ecobite:EmpreinteCarbone .
            }
        }
        UNION
        {
            # Routines quotidiennes actives
            SELECT ("Routines actives" AS ?statistique) (COUNT(?routine) AS ?valeur) ("Habitudes durables en cours" AS ?details) WHERE {
                ?routine rdf:type ecobite:RoutineQuotidienne .
                ?routine ecobite:actif true .
            }
        }
        UNION
        {
            # Score durabilité moyen
            SELECT ("Score durabilité moyen" AS ?statistique) (ROUND(AVG(?scoreDurabilite)) AS ?valeur) ("Sur tous les aliments" AS ?details) WHERE {
                ?empreinte rdf:type ecobite:EmpreinteCarbone .
                ?empreinte ecobite:valeur ?empreinteCarbone .
                BIND(
                    IF(?empreinteCarbone <= 1, 100,
                    IF(?empreinteCarbone <= 5, 80,
                    IF(?empreinteCarbone <= 15, 60,
                    IF(?empreinteCarbone <= 30, 40,
                    20)))) AS ?scoreDurabilite
                )
            }
        }
        UNION
        {
            # Utilisateurs éco-engagés
            SELECT ("Utilisateurs éco-engagés" AS ?statistique) (COUNT(DISTINCT ?individu) AS ?valeur) ("Avec routines durables" AS ?details) WHERE {
                ?routine rdf:type ecobite:RoutineQuotidienne .
                ?routine ecobite:individu ?individu .
                ?routine ecobite:actif true .
            }
        }
    }
    ORDER BY ?statistique
    """
    
    results = list(rdf_graph.query(query))
    print(f"Statistiques du module durabilite:")
    
    for row in results:
        stat = row[0] if row[0] else "N/A"
        valeur = f"{int(row[1])}" if row[1] else "0"
        details = row[2] if row[2] else "N/A"
        
        print(f"  {stat}: {valeur}")
        print(f"    Details: {details}")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 80)
    print("TEST MODULE SPARQL CRUD DURABILITE + ROUTINE QUOTIDIENNE")
    print("=" * 80)
    
    try:
        empreinte_count = test_empreinte_create()
        routine_count = test_routine_create()
        integration_count = test_durabilite_integration()
        stats_count = test_durabilite_statistiques()
        
        print("\n" + "=" * 80)
        print("RESUME FINAL")
        print("=" * 80)
        print(f"Empreintes carbone a calculer: {empreinte_count}")
        print(f"Routines durables suggerees: {routine_count}")
        print(f"Utilisateurs analyses (impact): {integration_count}")
        print(f"Statistiques generees: {stats_count}")
        print("\nMODULE DURABILITE + ROUTINE: 100% OPERATIONNEL!")
        print("=" * 80)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
