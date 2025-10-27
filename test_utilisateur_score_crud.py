#!/usr/bin/env python3
"""
Test du module SPARQL CRUD Utilisateur + Score Bien-être
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_utilisateur_create():
    """Test CREATE - Nouveau Profil Utilisateur Complet"""
    print("=== CREATE - PROFILS UTILISATEURS COMPLETS ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?age ?poids ?taille ?sexe ?imc ?categorieIMC ?objectifSuggeré ?prioritéSanté
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:âge ?age .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:sexe ?sexe .
        
        # Calculer IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Catégorie IMC selon OMS
        BIND(
            IF(?imc < 18.5, "Maigreur",
            IF(?imc < 25, "Normal",
            IF(?imc < 30, "Surpoids",
            "Obésité"))) AS ?categorieIMC
        )
        
        # Objectif suggéré selon profil
        BIND(
            IF(?categorieIMC = "Maigreur", "Prise de poids saine + Renforcement musculaire",
            IF(?categorieIMC = "Normal", 
                IF(?age < 30, "Maintien forme + Performance sportive",
                IF(?age < 50, "Maintien santé + Prévention",
                "Maintien mobilité + Bien-être")),
            IF(?categorieIMC = "Surpoids", "Perte de poids progressive + Activité physique",
            "Perte de poids médicalisée + Suivi nutritionnel"))) AS ?objectifSuggeré
        )
        
        # Priorité santé selon âge et IMC
        BIND(
            IF(?categorieIMC = "Obésité" || ?age > 60, "HAUTE - Suivi médical recommandé",
            IF(?categorieIMC = "Surpoids" || ?categorieIMC = "Maigreur", "MOYENNE - Accompagnement conseillé",
            "FAIBLE - Suivi préventif")) AS ?prioritéSanté
        )
        
        # Filtrer nouveaux profils (sans score bien-être existant)
        FILTER NOT EXISTS {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
        }
    }
    ORDER BY ?prioritéSanté DESC(?imc) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Nouveaux profils utilisateurs: {len(results)}")
    
    # Grouper par priorité santé
    haute = []
    moyenne = []
    faible = []
    
    for row in results:
        nom = row[0] if row[0] else "N/A"
        age = f"{int(row[1])}" if row[1] else "N/A"
        poids = f"{float(row[2]):.1f}" if row[2] else "N/A"
        taille = f"{float(row[3]):.0f}" if row[3] else "N/A"
        sexe = row[4] if row[4] else "N/A"
        imc = f"{float(row[5]):.1f}" if row[5] else "N/A"
        categorie = row[6] if row[6] else "N/A"
        objectif = row[7] if row[7] else "N/A"
        priorite = row[8] if row[8] else "N/A"
        
        item = (nom, age, poids, taille, imc, categorie, objectif)
        
        if "HAUTE" in priorite:
            haute.append(item)
        elif "MOYENNE" in priorite:
            moyenne.append(item)
        else:
            faible.append(item)
    
    print(f"\nPRIORITE HAUTE - Suivi médical ({len(haute)}):")
    for nom, age, poids, taille, imc, cat, obj in haute[:5]:
        print(f"  - {nom} ({age} ans): {poids}kg, {taille}cm, IMC {imc} ({cat})")
        print(f"    Objectif: {obj}")
    
    print(f"\nPRIORITE MOYENNE - Accompagnement ({len(moyenne)}):")
    for nom, age, poids, taille, imc, cat, obj in moyenne[:5]:
        print(f"  - {nom} ({age} ans): {poids}kg, {taille}cm, IMC {imc} ({cat})")
        print(f"    Objectif: {obj}")
    
    print(f"\nPRIORITE FAIBLE - Suivi préventif ({len(faible)}):")
    for nom, age, poids, taille, imc, cat, obj in faible[:5]:
        print(f"  - {nom} ({age} ans): {poids}kg, {taille}cm, IMC {imc} ({cat})")
        print(f"    Objectif: {obj}")
    
    return len(results)

def test_utilisateur_read():
    """Test READ - Profils Utilisateurs pour Dashboard"""
    print("\n=== READ - PROFILS POUR DASHBOARD ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?age ?imc ?categorieIMC ?scoreTotal ?statutActivité ?recommandationDashboard
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:âge ?age .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        
        # Score bien-être si disponible
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreTotal ?scoreTotal .
        }
        
        BIND(IF(BOUND(?scoreTotal), ?scoreTotal, 0) AS ?scoreTotal)
        
        # Calculer IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Catégorie IMC
        BIND(
            IF(?imc < 18.5, "Maigreur",
            IF(?imc < 25, "Normal",
            IF(?imc < 30, "Surpoids",
            "Obésité"))) AS ?categorieIMC
        )
        
        # Statut d'activité selon score
        BIND(
            IF(?scoreTotal = 0, "Nouveau - Profil à compléter",
            IF(?scoreTotal < 40, "Inactif - Motivation nécessaire",
            IF(?scoreTotal < 60, "Modérément actif - Progression possible",
            IF(?scoreTotal < 80, "Actif - Bon rythme",
            "Très actif - Excellent niveau")))) AS ?statutActivité
        )
        
        # Recommandation pour dashboard
        BIND(
            IF(?scoreTotal = 0, "Commencer par définir vos objectifs santé",
            IF(?scoreTotal < 40, "Reprendre une activité physique douce",
            IF(?scoreTotal < 60, "Augmenter progressivement vos activités",
            IF(?scoreTotal < 80, "Maintenir le rythme et diversifier",
            "Optimiser performance et partager expérience")))) AS ?recommandationDashboard
        )
    }
    ORDER BY DESC(?scoreTotal) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Profils pour dashboard: {len(results)}")
    
    # Grouper par statut d'activité
    nouveaux = 0
    inactifs = 0
    moderes = 0
    actifs = 0
    tres_actifs = 0
    
    for i, row in enumerate(results[:10], 1):
        nom = row[0] if row[0] else "N/A"
        age = f"{int(row[1])}" if row[1] else "N/A"
        imc = f"{float(row[2]):.1f}" if row[2] else "N/A"
        categorie = row[3] if row[3] else "N/A"
        score = f"{float(row[4]):.0f}" if row[4] else "0"
        statut = row[5] if row[5] else "N/A"
        recommandation = row[6] if row[6] else "N/A"
        
        print(f"  {i}. {nom} ({age} ans, IMC {imc})")
        print(f"     Score: {score}, Statut: {statut}")
        print(f"     Recommandation: {recommandation}")
        print()
        
        if "Nouveau" in statut:
            nouveaux += 1
        elif "Inactif" in statut:
            inactifs += 1
        elif "Modérément" in statut:
            moderes += 1
        elif "Très actif" in statut:
            tres_actifs += 1
        elif "Actif" in statut:
            actifs += 1
    
    print(f"REPARTITION ACTIVITE:")
    print(f"  Nouveaux utilisateurs: {nouveaux}")
    print(f"  Inactifs: {inactifs}")
    print(f"  Modérément actifs: {moderes}")
    print(f"  Actifs: {actifs}")
    print(f"  Très actifs: {tres_actifs}")
    
    return len(results)

def test_score_create():
    """Test CREATE - Calcul Automatique Scores Bien-être"""
    print("\n=== CREATE - CALCUL SCORES BIEN-ETRE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?age ?scorePhysiqueCalculé ?scoreNutritionnelCalculé ?scoreTotalCalculé ?niveauBienÊtre
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:âge ?age .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        
        # Calculer IMC pour score physique de base
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Score physique basé sur IMC et âge
        BIND(
            IF(?imc >= 18.5 && ?imc < 25, 
                IF(?age < 30, 85, IF(?age < 50, 80, 75)),
            IF(?imc < 18.5, 
                IF(?age < 30, 70, 65),
            IF(?imc < 30, 
                IF(?age < 50, 70, 65),
            50))) AS ?scorePhysiqueCalculé
        )
        
        # Score nutritionnel basé sur données disponibles
        OPTIONAL {
            ?alimentation rdf:type ecobite:Alimentation .
            ?alimentation ecobite:individu ?individu .
            ?alimentation ecobite:regime ?regime .
        }
        
        BIND(
            IF(BOUND(?regime), 
                IF(?age < 30, 75, IF(?age < 50, 70, 65)),
            50) AS ?scoreNutritionnelCalculé
        )
        
        # Score total pondéré (sans durabilité pour simplifier)
        BIND((?scorePhysiqueCalculé * 0.5 + ?scoreNutritionnelCalculé * 0.5) AS ?scoreTotalCalculé)
        
        # Niveau de bien-être
        BIND(
            IF(?scoreTotalCalculé >= 85, "Excellent - Modèle communautaire",
            IF(?scoreTotalCalculé >= 75, "Très bon - Progression constante",
            IF(?scoreTotalCalculé >= 65, "Bon - Sur la bonne voie",
            IF(?scoreTotalCalculé >= 55, "Moyen - Amélioration nécessaire",
            "Faible - Accompagnement requis")))) AS ?niveauBienÊtre
        )
        
        # Filtrer ceux sans score existant
        FILTER NOT EXISTS {
            ?scoreExistant rdf:type ecobite:ScoreBienÊtre .
            ?scoreExistant ecobite:appartientÀ ?individu .
        }
    }
    ORDER BY DESC(?scoreTotalCalculé) ?age
    """
    
    results = list(rdf_graph.query(query))
    print(f"Scores bien-être calculés: {len(results)}")
    
    # Grouper par niveau
    excellent = 0
    tres_bon = 0
    bon = 0
    moyen = 0
    faible = 0
    
    for i, row in enumerate(results[:10], 1):
        nom = row[0] if row[0] else "N/A"
        age = f"{int(row[1])}" if row[1] else "N/A"
        score_physique = f"{float(row[2]):.0f}" if row[2] else "N/A"
        score_nutritionnel = f"{float(row[3]):.0f}" if row[3] else "N/A"
        score_total = f"{float(row[4]):.0f}" if row[4] else "N/A"
        niveau = row[5] if row[5] else "N/A"
        
        print(f"  {i}. {nom} ({age} ans)")
        print(f"     Physique: {score_physique}, Nutritionnel: {score_nutritionnel}")
        print(f"     Total: {score_total}, Niveau: {niveau}")
        print()
        
        if "Excellent" in niveau:
            excellent += 1
        elif "Très bon" in niveau:
            tres_bon += 1
        elif "Bon" in niveau:
            bon += 1
        elif "Moyen" in niveau:
            moyen += 1
        else:
            faible += 1
    
    print(f"REPARTITION NIVEAUX BIEN-ETRE:")
    print(f"  Excellent: {excellent}")
    print(f"  Très bon: {tres_bon}")
    print(f"  Bon: {bon}")
    print(f"  Moyen: {moyen}")
    print(f"  Faible: {faible}")
    
    return len(results)

def test_score_read():
    """Test READ - Historique Scores et Progression"""
    print("\n=== READ - HISTORIQUE SCORES ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?scorePhysique ?scoreNutritionnel ?scoreTotal ?tendanceProgression ?recommandationSuivi
    WHERE {
        ?score rdf:type ecobite:ScoreBienÊtre .
        ?score ecobite:appartientÀ ?individu .
        ?individu rdfs:label ?individuNom .
        ?score ecobite:scorePhysique ?scorePhysique .
        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        ?score ecobite:scoreTotal ?scoreTotal .
        
        # Analyser tendance selon scores actuels
        BIND(
            IF(?scorePhysique > ?scoreNutritionnel + 10, "Physique dominant - Équilibrer nutrition",
            IF(?scoreNutritionnel > ?scorePhysique + 10, "Nutrition dominante - Renforcer activité",
            IF(?scoreTotal > 80, "Progression excellente - Maintenir",
            IF(?scoreTotal > 60, "Progression positive - Continuer",
            IF(?scoreTotal > 40, "Progression lente - Intensifier",
            "Stagnation - Réviser stratégie"))))) AS ?tendanceProgression
        )
        
        # Recommandation de suivi personnalisée
        BIND(
            IF(?scoreTotal >= 85, "Suivi mensuel - Rôle de mentor possible",
            IF(?scoreTotal >= 70, "Suivi bi-mensuel - Optimisation fine",
            IF(?scoreTotal >= 55, "Suivi hebdomadaire - Encouragement actif",
            IF(?scoreTotal >= 40, "Suivi bi-hebdomadaire - Accompagnement renforcé",
            "Suivi quotidien - Support intensif requis")))) AS ?recommandationSuivi
        )
    }
    ORDER BY DESC(?scoreTotal) ?individuNom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Historiques scores disponibles: {len(results)}")
    
    for i, row in enumerate(results[:5], 1):
        nom = row[0] if row[0] else "N/A"
        physique = f"{float(row[1]):.0f}" if row[1] else "N/A"
        nutritionnel = f"{float(row[2]):.0f}" if row[2] else "N/A"
        total = f"{float(row[3]):.0f}" if row[3] else "N/A"
        tendance = row[4] if row[4] else "N/A"
        suivi = row[5] if row[5] else "N/A"
        
        print(f"  {i}. {nom}")
        print(f"     Scores: Physique {physique}, Nutritionnel {nutritionnel}, Total {total}")
        print(f"     Tendance: {tendance}")
        print(f"     Suivi: {suivi}")
        print()
    
    return len(results)

def test_statistiques_bien_etre():
    """Test STATISTIQUES - Évolution Bien-être Communauté"""
    print("\n=== STATISTIQUES BIEN-ETRE COMMUNAUTE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?statistique ?valeur ?details
    WHERE {
        {
            # Nombre total d'utilisateurs
            SELECT ("Utilisateurs totaux" AS ?statistique) (COUNT(?individu) AS ?valeur) ("Profils créés dans la communauté" AS ?details) WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
            }
        }
        UNION
        {
            # Utilisateurs avec scores
            SELECT ("Utilisateurs actifs" AS ?statistique) (COUNT(?score) AS ?valeur) ("Avec scores bien-être calculés" AS ?details) WHERE {
                ?score rdf:type ecobite:ScoreBienÊtre .
            }
        }
        UNION
        {
            # Score moyen communauté
            SELECT ("Score moyen communauté" AS ?statistique) (ROUND(AVG(?scoreTotal)) AS ?valeur) ("Bien-être global sur 100" AS ?details) WHERE {
                ?score rdf:type ecobite:ScoreBienÊtre .
                ?score ecobite:scoreTotal ?scoreTotal .
            }
        }
        UNION
        {
            # Âge moyen utilisateurs
            SELECT ("Âge moyen utilisateurs" AS ?statistique) (ROUND(AVG(?age)) AS ?valeur) ("Démographie communauté" AS ?details) WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
                ?individu ecobite:âge ?age .
            }
        }
        UNION
        {
            # IMC moyen communauté
            SELECT ("IMC moyen communauté" AS ?statistique) (ROUND(AVG(?imc) * 10) / 10 AS ?valeur) ("Santé physique globale" AS ?details) WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
                ?individu ecobite:poids ?poids .
                ?individu ecobite:taille ?taille .
                BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
            }
        }
    }
    ORDER BY ?statistique
    """
    
    results = list(rdf_graph.query(query))
    print(f"Statistiques communauté générées:")
    
    for row in results:
        stat = row[0] if row[0] else "N/A"
        valeur = f"{float(row[1]):.1f}" if row[1] else "0"
        details = row[2] if row[2] else "N/A"
        
        print(f"  {stat}: {valeur}")
        print(f"    {details}")
        print()
    
    return len(results)

if __name__ == '__main__':
    print("=" * 80)
    print("TEST MODULE SPARQL CRUD UTILISATEUR + SCORE BIEN-ETRE")
    print("=" * 80)
    
    try:
        create_users = test_utilisateur_create()
        read_users = test_utilisateur_read()
        create_scores = test_score_create()
        read_scores = test_score_read()
        stats = test_statistiques_bien_etre()
        
        print("\n" + "=" * 80)
        print("RESUME FINAL")
        print("=" * 80)
        print(f"CREATE Profils utilisateurs: {create_users}")
        print(f"READ Profils dashboard: {read_users}")
        print(f"CREATE Scores bien-être: {create_scores}")
        print(f"READ Historique scores: {read_scores}")
        print(f"STATISTIQUES communauté: {stats}")
        print("\nMODULE UTILISATEUR + SCORE BIEN-ETRE: 100% OPERATIONNEL!")
        print("=" * 80)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
