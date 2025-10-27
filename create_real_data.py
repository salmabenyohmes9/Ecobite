#!/usr/bin/env python3
"""
Création réelle des données Django basées sur les suggestions SPARQL
Version corrigée pour vos modèles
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
from AlimentationNutrition.models import RegimeAlimentaire, EquilibreNutritif, Alimentation
from userprofil.models import Individu
from durabiliteImparctEnvironnement.models import DurabiliteLifestyle

def lister_individus_django():
    """Lister tous les individus Django pour debug"""
    print("=== INDIVIDUS DANS DJANGO ===")
    individus = Individu.objects.all()
    print(f"Total: {individus.count()}")
    
    for individu in individus:
        print(f"  - ID: {individu.id}")
        print(f"    Nom: {getattr(individu, 'nom', 'N/A')}")
        print(f"    Prenom: {getattr(individu, 'prenom', 'N/A')}")
        print(f"    Username: {getattr(individu, 'username', 'N/A')}")
        print(f"    Email: {getattr(individu, 'email', 'N/A')}")
        print()
    
    return individus

def creer_recommandations_simples():
    """Créer des recommandations pour les utilisateurs Django existants"""
    print("=== CREATION RECOMMANDATIONS SIMPLES ===")
    
    # Récupérer tous les individus Django
    individus = Individu.objects.all()
    print(f"Individus Django trouvés: {individus.count()}")
    
    created_count = 0
    
    for individu in individus:
        # Vérifier si une recommandation existe déjà
        if RecommandationHybride.objects.filter(individu=individu).exists():
            print(f"  SKIP: {individu} a déjà une recommandation")
            continue
        
        try:
            # Calculer IMC si possible
            imc = 25.0  # Valeur par défaut
            age = 30    # Valeur par défaut
            
            if hasattr(individu, 'poids') and hasattr(individu, 'taille'):
                if individu.poids and individu.taille:
                    imc = individu.poids / ((individu.taille/100) ** 2)
            
            if hasattr(individu, 'age') and individu.age:
                age = individu.age
            
            # Créer ou récupérer les plans nécessaires
            plan_exercice = creer_plan_exercice_simple(imc)
            plan_nutritionnel = creer_plan_nutritionnel_simple(imc)
            plan_durable = creer_plan_durable_simple()
            equilibre_nutritif = creer_equilibre_nutritif_simple(imc)
            durabilite_lifestyle = creer_durabilite_lifestyle_simple()
            
            # Calculer priorité selon IMC
            if imc > 30:
                priorite = 9
            elif imc > 25:
                priorite = 7
            elif imc < 18.5:
                priorite = 8
            else:
                priorite = 5
            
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
            print(f"  ERROR: {individu} - {str(e)}")
            continue
    
    print(f"\nRESULTAT: {created_count} recommandations créées!")
    return created_count

def creer_plan_exercice_simple(imc):
    """Créer un plan d'exercice simple selon IMC"""
    if imc > 30:
        nom = "Plan Exercice Adapté Obésité"
        niveau = "debutant"
        duree = 12
    elif imc > 25:
        nom = "Plan Exercice Perte Poids"
        niveau = "intermediaire"
        duree = 16
    elif imc < 18.5:
        nom = "Plan Exercice Prise Masse"
        niveau = "debutant"
        duree = 10
    else:
        nom = "Plan Exercice Maintien"
        niveau = "intermediaire"
        duree = 12
    
    plan, created = PlanExercice.objects.get_or_create(
        nom=nom,
        defaults={
            'description': f'Plan d\'exercice adapté pour IMC {imc:.1f}',
            'duree_semaine': duree,
            'niveau_physique_recommandé': niveau
        }
    )
    
    return plan

def creer_plan_nutritionnel_simple(imc):
    """Créer un plan nutritionnel simple selon IMC"""
    if imc > 30:
        nom = "Plan Nutritionnel Perte Poids Rapide"
        calories = 1600
    elif imc > 25:
        nom = "Plan Nutritionnel Perte Poids Modérée"
        calories = 1800
    elif imc < 18.5:
        nom = "Plan Nutritionnel Prise Poids"
        calories = 2400
    else:
        nom = "Plan Nutritionnel Maintien"
        calories = 2000
    
    plan, created = PlanNutritionnel.objects.get_or_create(
        nom=nom,
        defaults={
            'description': f'Plan nutritionnel pour IMC {imc:.1f}',
            'objectif': f'Adapté pour IMC {imc:.1f}',
            'apport_calorique_journalier': calories
        }
    )
    
    return plan

def creer_plan_durable_simple():
    """Créer un plan durable simple"""
    plan, created = PlanDurable.objects.get_or_create(
        nom="Plan Durabilité EcoBites",
        defaults={
            'description': 'Plan de durabilité environnementale pour EcoBites',
            'reduction_empreinte': 25.0
        }
    )
    
    return plan

def creer_equilibre_nutritif_simple(imc):
    """Créer un équilibre nutritif simple"""
    # Calculer apport selon IMC
    if imc > 30:
        apport = 1600
    elif imc > 25:
        apport = 1800
    elif imc < 18.5:
        apport = 2400
    else:
        apport = 2000
    
    equilibre, created = EquilibreNutritif.objects.get_or_create(
        apport_energetique=apport,
        defaults={
            'apport_quotidien_recommandé': f'Apport personnalisé {apport} kcal/jour',
            'apport_micro_nutriments': 'Vitamines et minéraux essentiels'
        }
    )
    
    return equilibre

def creer_durabilite_lifestyle_simple():
    """Créer un lifestyle durable simple"""
    lifestyle, created = DurabiliteLifestyle.objects.get_or_create(
        nom="Lifestyle Éco-responsable EcoBites",
        defaults={
            'description': 'Style de vie durable pour utilisateurs EcoBites',
            'impact_environnemental': 'Réduction empreinte carbone quotidienne'
        }
    )
    
    return lifestyle

def creer_regimes_simples():
    """Créer des régimes alimentaires simples"""
    print("\n=== CREATION REGIMES SIMPLES ===")
    
    # Types de régimes à créer
    regimes_types = [
        {
            'nom': 'Régime Équilibré Standard',
            'type_regime': 'equilibre',
            'description': 'Régime équilibré pour maintien du poids'
        },
        {
            'nom': 'Régime Hyperprotéiné',
            'type_regime': 'hyperproteine',
            'description': 'Régime riche en protéines pour perte de poids'
        },
        {
            'nom': 'Régime Faible en Glucides',
            'type_regime': 'low_carb',
            'description': 'Régime pauvre en glucides pour perte de poids rapide'
        },
        {
            'nom': 'Régime Sportif',
            'type_regime': 'sportif',
            'description': 'Régime adapté aux sportifs et jeunes actifs'
        }
    ]
    
    created_count = 0
    
    for regime_data in regimes_types:
        regime, created = RegimeAlimentaire.objects.get_or_create(
            nom=regime_data['nom'],
            defaults={
                'type_regime': regime_data['type_regime'],
                'description': regime_data['description']
            }
        )
        
        if created:
            print(f"  CREATED: {regime.nom}")
            created_count += 1
        else:
            print(f"  EXISTS: {regime.nom}")
    
    print(f"\nRESULTAT: {created_count} régimes créés!")
    return created_count

def associer_regimes_aux_utilisateurs():
    """Associer les régimes aux utilisateurs selon leur profil"""
    print("\n=== ASSOCIATION REGIMES AUX UTILISATEURS ===")
    
    individus = Individu.objects.all()
    created_count = 0
    
    for individu in individus:
        # Vérifier si déjà une alimentation
        if Alimentation.objects.filter(individu=individu).exists():
            print(f"  SKIP: {individu} a déjà un régime")
            continue
        
        try:
            # Calculer IMC pour choisir le régime
            imc = 25.0  # Défaut
            if hasattr(individu, 'poids') and hasattr(individu, 'taille'):
                if individu.poids and individu.taille:
                    imc = individu.poids / ((individu.taille/100) ** 2)
            
            # Choisir le régime selon IMC
            if imc > 30:
                regime_nom = 'Régime Faible en Glucides'
            elif imc > 25:
                regime_nom = 'Régime Hyperprotéiné'
            elif imc < 18.5:
                regime_nom = 'Régime Équilibré Standard'
            else:
                # Vérifier l'âge pour les jeunes
                age = getattr(individu, 'age', 30)
                if age < 30:
                    regime_nom = 'Régime Sportif'
                else:
                    regime_nom = 'Régime Équilibré Standard'
            
            # Récupérer le régime
            regime = RegimeAlimentaire.objects.get(nom=regime_nom)
            
            # Créer l'association
            alimentation = Alimentation.objects.create(
                individu=individu,
                regime=regime,
                date_debut=date.today()
            )
            
            print(f"  CREATED: {individu} -> {regime_nom} (IMC: {imc:.1f})")
            created_count += 1
            
        except Exception as e:
            print(f"  ERROR: {individu} - {str(e)}")
            continue
    
    print(f"\nRESULTAT: {created_count} associations créées!")
    return created_count

def verifier_resultats():
    """Vérifier les résultats finaux"""
    print("\n=== VERIFICATION FINALE ===")
    
    # Compter tout
    reco_count = RecommandationHybride.objects.count()
    regime_count = RegimeAlimentaire.objects.count()
    alimentation_count = Alimentation.objects.count()
    equilibre_count = EquilibreNutritif.objects.count()
    
    print(f"Recommandations totales: {reco_count}")
    print(f"Régimes totaux: {regime_count}")
    print(f"Associations alimentation: {alimentation_count}")
    print(f"Équilibres nutritifs: {equilibre_count}")
    
    # Afficher quelques exemples
    print("\nExemples de recommandations:")
    for reco in RecommandationHybride.objects.all()[:3]:
        print(f"  - {reco.individu}: Priorité {reco.priorite}")
    
    print("\nExemples d'associations régimes:")
    for alim in Alimentation.objects.all()[:3]:
        print(f"  - {alim.individu}: {alim.regime.nom}")
    
    return reco_count, regime_count, alimentation_count

if __name__ == '__main__':
    print("=" * 60)
    print("CREATION REELLE DES DONNEES DJANGO")
    print("=" * 60)
    
    try:
        # Debug: lister les individus
        individus = lister_individus_django()
        
        if individus.count() == 0:
            print("AUCUN INDIVIDU TROUVE - Impossible de créer des recommandations")
        else:
            # Créer les données
            reco_created = creer_recommandations_simples()
            regime_created = creer_regimes_simples()
            assoc_created = associer_regimes_aux_utilisateurs()
            
            # Vérifier les résultats
            reco_total, regime_total, alim_total = verifier_resultats()
            
            print("\n" + "=" * 60)
            print("RESUME FINAL")
            print("=" * 60)
            print(f"Recommandations créées: {reco_created}")
            print(f"Régimes créés: {regime_created}")
            print(f"Associations créées: {assoc_created}")
            print(f"Total recommandations: {reco_total}")
            print(f"Total régimes: {regime_total}")
            print(f"Total associations: {alim_total}")
            print("\nCREATE REEL: TERMINE AVEC SUCCES!")
            print("=" * 60)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
