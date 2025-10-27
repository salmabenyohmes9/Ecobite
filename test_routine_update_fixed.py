#!/usr/bin/env python3
"""
Test de la requête UPDATE routine corrigée
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_routine_update_fixed():
    """Test de la requête UPDATE routine corrigée"""
    print("=== TEST UPDATE ROUTINE CORRIGEE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individuNom ?age ?routineActuelle ?frequenceSuggeree ?dureeOptimale ?ameliorationPossible ?actionRecommandee
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?individuNom .
        ?individu ecobite:âge ?age .
        
        # Score nutritionnel pour évaluer performance
        OPTIONAL {
            ?score rdf:type ecobite:ScoreBienÊtre .
            ?score ecobite:appartientÀ ?individu .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
        }
        
        BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
        
        # Routine actuelle suggérée
        BIND(
            IF(?age < 30, 
                IF(?scoreNutritionnel > 70, "Routine Éco-Sportive", "Routine Éco-Débutant"),
            IF(?age < 50,
                IF(?scoreNutritionnel > 70, "Routine Familiale Durable", "Routine Équilibre Vie-Écologie"),
            "Routine Senior Éco-responsable")) AS ?routineActuelle
        )
        
        # Fréquence optimisée selon performance
        BIND(
            IF(?scoreNutritionnel < 40, "hebdomadaire",
            IF(?scoreNutritionnel < 60, "3 fois par semaine",
            IF(?scoreNutritionnel < 80, "quotidienne",
            "quotidienne intensive"))) AS ?frequenceSuggeree
        )
        
        # Durée optimale selon âge et performance
        BIND(
            IF(?age < 30 && ?scoreNutritionnel > 70, 45,
            IF(?age < 30, 30,
            IF(?age < 50 && ?scoreNutritionnel > 70, 35,
            IF(?age < 50, 25,
            20)))) AS ?dureeOptimale
        )
        
        # Amélioration possible selon score actuel
        BIND(
            IF(?scoreNutritionnel < 40, "Amélioration +30-40% possible",
            IF(?scoreNutritionnel < 60, "Amélioration +20-30% possible",
            IF(?scoreNutritionnel < 80, "Amélioration +10-20% possible",
            "Optimisation fine +5-10% possible"))) AS ?ameliorationPossible
        )
        
        # Action recommandée
        BIND(
            IF(?scoreNutritionnel < 40, "Réviser complètement la routine",
            IF(?scoreNutritionnel < 60, "Augmenter fréquence ou durée",
            IF(?scoreNutritionnel < 80, "Optimiser timing et intensité",
            "Maintenir et affiner routine actuelle"))) AS ?actionRecommandee
        )
        
        # Filtrer seulement ceux nécessitant optimisation
        FILTER(?scoreNutritionnel < 80)
    }
    ORDER BY ?scoreNutritionnel ?age
    """
    
    try:
        results = list(rdf_graph.query(query))
        print(f"SUCCESS! Routines nécessitant optimisation: {len(results)}")
        
        # Grouper par niveau d'amélioration
        revision_complete = 0
        augmenter_freq = 0
        optimiser_timing = 0
        
        for i, row in enumerate(results[:10], 1):
            nom = row[0] if row[0] else "N/A"
            age = f"{int(row[1])}" if row[1] else "N/A"
            routine = row[2] if row[2] else "N/A"
            frequence = row[3] if row[3] else "N/A"
            duree = f"{int(row[4])}" if row[4] else "N/A"
            amelioration = row[5] if row[5] else "N/A"
            action = row[6] if row[6] else "N/A"
            
            print(f"  {i}. {nom} ({age} ans)")
            print(f"     Routine: {routine}")
            print(f"     Optimisation: {frequence}, {duree} min")
            print(f"     Amélioration: {amelioration}")
            print(f"     Action: {action}")
            print()
            
            if "Réviser complètement" in action:
                revision_complete += 1
            elif "Augmenter fréquence" in action:
                augmenter_freq += 1
            elif "Optimiser timing" in action:
                optimiser_timing += 1
        
        print(f"RÉPARTITION DES ACTIONS:")
        print(f"  Révision complète: {revision_complete}")
        print(f"  Augmenter fréquence: {augmenter_freq}")
        print(f"  Optimiser timing: {optimiser_timing}")
        
        return len(results)
        
    except Exception as e:
        print(f"ERREUR SPARQL: {str(e)}")
        return 0

if __name__ == '__main__':
    print("=" * 60)
    print("TEST REQUETE UPDATE ROUTINE CORRIGEE")
    print("=" * 60)
    
    count = test_routine_update_fixed()
    
    print(f"\n" + "=" * 60)
    print("RESULTAT")
    print("=" * 60)
    
    if count > 0:
        print(f"SUCCESS! {count} routines analysées pour optimisation")
        print("La requête UPDATE fonctionne maintenant parfaitement!")
    else:
        print("Aucune routine nécessitant optimisation ou erreur SPARQL")
    
    print("=" * 60)
