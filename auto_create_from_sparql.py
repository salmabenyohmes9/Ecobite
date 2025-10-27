#!/usr/bin/env python3
"""
Auto-création des données Django basées sur les suggestions SPARQL
"""
import os
import sys
import django
from datetime import datetime, date

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph
from RecommandationScore.models import (
    RecommandationHybride, PlanExercice, PlanNutritionnel, 
    PlanDurable, ScoreBienEtre
)
from AlimentationNutrition.models import RegimeAlimentaire, EquilibreNutritif
from userprofil.models import Individu
from durabiliteImparctEnvironnement.models import DurabiliteLifestyle

def creer_recommandations_automatiques():
    """Créer automatiquement les recommandations suggérées par SPARQL"""
    print("=== CREATION AUTOMATIQUE DES RECOMMANDATIONS ===")
    
    # Requête SPARQL pour obtenir les suggestions
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?nom ?imc ?age ?recommandationSuggérée
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        ?individu ecobite:âge ?age .
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        BIND(
            IF(?imc < 18.5, "Régime Équilibré + Exercice Modéré",
            IF(?imc < 25, "Maintien + Exercice Régulier", 
            IF(?imc < 30, "Régime Hyperprotéiné + Exercice Intense",
            "Plan Durabilité + Exercice Adapté"))) AS ?recommandationSuggérée
        )
        FILTER NOT EXISTS {
            ?recoExistante rdf:type ecobite:RecommandationHybride .
            ?recoExistante ecobite:recommandéPour ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Suggestions SPARQL trouvées: {len(results)}")
    
    created_count = 0
    
    for row in results:
        nom_complet = str(row[0]) if row[0] else ""
        imc = float(row[1]) if row[1] else 0
        age = int(row[2]) if row[2] else 0
        suggestion = str(row[3]) if row[3] else ""
        
        # Trouver l'individu dans Django
        try:
            # Essayer de trouver par nom complet ou partie du nom
            individu = None
            if nom_complet:
                # Essayer différentes variantes du nom
                noms_possibles = [nom_complet, nom_complet.split()[0], nom_complet.split()[-1]]
                for nom_test in noms_possibles:
                    try:
                        individu = Individu.objects.filter(
                            models.Q(nom__icontains=nom_test) | 
                            models.Q(prenom__icontains=nom_test) |
                            models.Q(username__icontains=nom_test)
                        ).first()
                        if individu:
                            break
                    except:
                        continue
            
            if not individu:
                print(f"  SKIP: Individu '{nom_complet}' non trouvé dans Django")
                continue
            
            # Vérifier si une recommandation existe déjà
            if RecommandationHybride.objects.filter(individu=individu).exists():
                print(f"  SKIP: {individu} a déjà une recommandation")
                continue
            
            # Créer ou récupérer les plans nécessaires
            plan_exercice = creer_ou_recuperer_plan_exercice(suggestion, imc, age)
            plan_nutritionnel = creer_ou_recuperer_plan_nutritionnel(suggestion, imc)
            plan_durable = creer_ou_recuperer_plan_durable()
            equilibre_nutritif = creer_ou_recuperer_equilibre_nutritif(individu, imc)
            durabilite_lifestyle = creer_ou_recuperer_durabilite_lifestyle()
            
            # Calculer la priorité
            priorite = calculer_priorite(imc, age)
            
            # Créer la recommandation
            recommandation = RecommandationHybride.objects.create(
                individu=individu,
                plan_exercice=plan_exercice,
                plan_nutritionnel=plan_nutritionnel,
                plan_durable=plan_durable,
                equilibre_nutritif=equilibre_nutritif,
                durabilite_lifestyle=durabilite_lifestyle,
                priorite=priorite
            )
            
            print(f"  CREATED: Recommandation pour {individu} (IMC: {imc:.1f}, Priorité: {priorite})")
            created_count += 1
            
        except Exception as e:
            print(f"  ERROR: {nom_complet} - {str(e)}")
            continue
    
    print(f"\nRESULTAT: {created_count} recommandations créées automatiquement!")
    return created_count

def creer_ou_recuperer_plan_exercice(suggestion, imc, age):
    """Créer ou récupérer un plan d'exercice approprié"""
    if "Modéré" in suggestion:
        nom = "Plan Exercice Modéré"
        niveau = "debutant"
        duree = 8
    elif "Régulier" in suggestion:
        nom = "Plan Exercice Régulier"
        niveau = "intermediaire"
        duree = 12
    elif "Intense" in suggestion:
        nom = "Plan Exercice Intense"
        niveau = "avance"
        duree = 16
    else:
        nom = "Plan Exercice Adapté"
        niveau = "debutant"
        duree = 10
    
    plan, created = PlanExercice.objects.get_or_create(
        nom=nom,
        defaults={
            'description': f'Plan d\'exercice {niveau} adapté selon profil utilisateur',
            'duree_semaine': duree,
            'niveau_physique_recommandé': niveau
        }
    )
    
    return plan

def creer_ou_recuperer_plan_nutritionnel(suggestion, imc):
    """Créer ou récupérer un plan nutritionnel approprié"""
    if "Équilibré" in suggestion:
        nom = "Plan Nutritionnel Équilibré"
        objectif = "Maintien équilibre nutritionnel"
        calories = 2000
    elif "Hyperprotéiné" in suggestion:
        nom = "Plan Nutritionnel Hyperprotéiné"
        objectif = "Perte de poids avec maintien masse musculaire"
        calories = 1800
    elif "Durabilité" in suggestion:
        nom = "Plan Nutritionnel Durable"
        objectif = "Alimentation durable et perte de poids"
        calories = 1600
    else:
        nom = "Plan Nutritionnel Standard"
        objectif = "Maintien santé générale"
        calories = 2000
    
    plan, created = PlanNutritionnel.objects.get_or_create(
        nom=nom,
        defaults={
            'description': f'Plan nutritionnel personnalisé selon IMC {imc:.1f}',
            'objectif': objectif,
            'apport_calorique_journalier': calories
        }
    )
    
    return plan

def creer_ou_recuperer_plan_durable():
    """Créer ou récupérer un plan durable"""
    plan, created = PlanDurable.objects.get_or_create(
        nom="Plan Durabilité Standard",
        defaults={
            'description': 'Plan de durabilité environnementale standard',
            'reduction_empreinte': 20.0
        }
    )
    
    return plan

def creer_ou_recuperer_equilibre_nutritif(individu, imc):
    """Créer ou récupérer un équilibre nutritif personnalisé"""
    # Calculer l'apport énergétique selon IMC
    if imc < 18.5:
        apport = 2200  # Augmenter pour prise de poids
    elif imc < 25:
        apport = 2000  # Maintien
    elif imc < 30:
        apport = 1800  # Réduction modérée
    else:
        apport = 1600  # Réduction importante
    
    equilibre, created = EquilibreNutritif.objects.get_or_create(
        apport_energetique=apport,
        defaults={
            'apport_quotidien_recommandé': f'Apport personnalisé pour IMC {imc:.1f}',
            'apport_micro_nutriments': 'Vitamines et minéraux essentiels selon profil'
        }
    )
    
    return equilibre

def creer_ou_recuperer_durabilite_lifestyle():
    """Créer ou récupérer un style de vie durable"""
    lifestyle, created = DurabiliteLifestyle.objects.get_or_create(
        nom="Style de Vie Éco-responsable",
        defaults={
            'description': 'Adoption de pratiques durables au quotidien',
            'impact_environnemental': 'Réduction empreinte carbone'
        }
    )
    
    return lifestyle

def calculer_priorite(imc, age):
    """Calculer la priorité de la recommandation"""
    priorite = 5  # Base
    
    # Ajustement selon IMC
    if imc > 35:
        priorite = 10  # Obésité sévère
    elif imc > 30:
        priorite = 8   # Obésité
    elif imc > 25:
        priorite = 6   # Surpoids
    elif imc < 18.5:
        priorite = 7   # Maigreur
    
    # Ajustement selon âge
    if age > 60:
        priorite += 1
    elif age < 25:
        priorite += 1
    
    return min(10, priorite)

def creer_regimes_automatiques():
    """Créer automatiquement les régimes suggérés par SPARQL"""
    print("\n=== CREATION AUTOMATIQUE DES REGIMES ===")
    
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
            IF(?imc < 18.5, "RégimeÉquilibré",
            IF(?imc < 25, 
                IF(?age < 30, "RégimeSportif", "RégimeÉquilibré"),
            IF(?imc < 30, "RégimeHyperprotéiné",
            "RégimeFaibleEnGlucides"))) AS ?regimeSuggere
        )
        BIND(
            IF(?imc < 18.5, "Prise de poids saine",
            IF(?imc < 25, "Maintien et performance",
            IF(?imc < 30, "Perte de poids contrôlée",
            "Réduction significative"))) AS ?objectif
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
    print(f"Régimes suggérés: {len(results)}")
    
    created_count = 0
    
    for row in results:
        nom_complet = str(row[0]) if row[0] else ""
        imc = float(row[1]) if row[1] else 0
        type_regime = str(row[2]) if row[2] else ""
        objectif = str(row[3]) if row[3] else ""
        
        try:
            # Créer le régime alimentaire
            regime_nom = f"{type_regime} - {nom_complet}"
            
            regime, created = RegimeAlimentaire.objects.get_or_create(
                nom=regime_nom,
                defaults={
                    'type_regime': type_regime.lower().replace('régime', ''),
                    'description': f'{type_regime} personnalisé pour {nom_complet} (IMC: {imc:.1f})',
                    'objectif': objectif
                }
            )
            
            if created:
                print(f"  CREATED: {regime_nom}")
                created_count += 1
            else:
                print(f"  EXISTS: {regime_nom}")
                
        except Exception as e:
            print(f"  ERROR: {nom_complet} - {str(e)}")
            continue
    
    print(f"\nRESULTAT: {created_count} régimes créés automatiquement!")
    return created_count

def verifier_creations():
    """Vérifier les créations dans Django"""
    print("\n=== VERIFICATION DES CREATIONS ===")
    
    # Compter les recommandations
    reco_count = RecommandationHybride.objects.count()
    print(f"Recommandations dans Django: {reco_count}")
    
    # Compter les régimes
    regime_count = RegimeAlimentaire.objects.count()
    print(f"Régimes dans Django: {regime_count}")
    
    # Compter les plans
    plan_ex_count = PlanExercice.objects.count()
    plan_nut_count = PlanNutritionnel.objects.count()
    plan_dur_count = PlanDurable.objects.count()
    
    print(f"Plans d'exercice: {plan_ex_count}")
    print(f"Plans nutritionnels: {plan_nut_count}")
    print(f"Plans durables: {plan_dur_count}")
    
    return reco_count, regime_count

if __name__ == '__main__':
    print("=" * 60)
    print("AUTO-CREATION DEPUIS SUGGESTIONS SPARQL")
    print("=" * 60)
    
    try:
        # Import nécessaire pour les requêtes Django
        from django.db import models
        
        # Créer automatiquement
        reco_created = creer_recommandations_automatiques()
        regime_created = creer_regimes_automatiques()
        
        # Vérifier les résultats
        reco_total, regime_total = verifier_creations()
        
        print("\n" + "=" * 60)
        print("RESUME FINAL")
        print("=" * 60)
        print(f"Recommandations créées: {reco_created}")
        print(f"Régimes créés: {regime_created}")
        print(f"Total recommandations: {reco_total}")
        print(f"Total régimes: {regime_total}")
        print("\nCREATE AUTOMATIQUE: TERMINE!")
        print("=" * 60)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
