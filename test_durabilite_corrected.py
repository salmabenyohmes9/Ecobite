#!/usr/bin/env python3
"""
Test des requêtes Durabilité + Routine corrigées (UPDATE, READ, DELETE)
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_empreinte_read_corrected():
    """Test READ empreinte carbone corrigé"""
    print("=== READ EMPREINTE CARBONE CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?empreinte ?nomAliment ?empreinteCarbone ?scoreDurabilite ?categorieImpact ?recommandationUsage
    WHERE {
        ?empreinte rdf:type ecobite:EmpreinteCarbone .
        ?empreinte rdfs:label ?nomAliment .
        ?empreinte ecobite:valeur ?empreinteCarbone .
        
        # Calculer le score de durabilité (inversé)
        BIND(
            IF(?empreinteCarbone <= 1, 100,
            IF(?empreinteCarbone <= 5, 80,
            IF(?empreinteCarbone <= 15, 60,
            IF(?empreinteCarbone <= 30, 40,
            20)))) AS ?scoreDurabilite
        )
        
        # Catégoriser l'impact environnemental
        BIND(
            IF(?empreinteCarbone <= 1, "Très faible impact",
            IF(?empreinteCarbone <= 5, "Faible impact",
            IF(?empreinteCarbone <= 15, "Impact modéré",
            IF(?empreinteCarbone <= 30, "Impact élevé",
            "Impact très élevé")))) AS ?categorieImpact
        )
        
        # Recommandation d'usage selon impact
        BIND(
            IF(?empreinteCarbone <= 1, "Consommation libre - Excellent choix écologique",
            IF(?empreinteCarbone <= 5, "Consommation régulière recommandée",
            IF(?empreinteCarbone <= 15, "Consommation modérée conseillée",
            IF(?empreinteCarbone <= 30, "Consommation occasionnelle seulement",
            "Limiter fortement - Chercher alternatives durables")))) AS ?recommandationUsage
        )
    }
    ORDER BY DESC(?empreinteCarbone) ?nomAliment
    """
    
    results = list(rdf_graph.query(query))
    print(f"Empreintes carbone trouvées: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        empreinte = f"{float(row[2]):.1f}" if row[2] else "N/A"
        score = f"{int(row[3])}" if row[3] else "N/A"
        impact = row[4] if row[4] else "N/A"
        recommandation = row[5] if row[5] else "N/A"
        
        print(f"  {i}. {nom}: {empreinte} kg CO2/kg")
        print(f"     Score durabilité: {score}, Impact: {impact}")
        print(f"     Recommandation: {recommandation}")
        print()
    
    return len(results)

def test_empreinte_update_corrected():
    """Test UPDATE empreinte carbone corrigé"""
    print("\n=== UPDATE EMPREINTE CARBONE CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?empreinte ?nomAliment ?empreinteActuelle ?nouvelleEmpreinteEstimee ?evolutionImpact ?actionRequise ?priorite
    WHERE {
        ?empreinte rdf:type ecobite:EmpreinteCarbone .
        ?empreinte rdfs:label ?nomAliment .
        ?empreinte ecobite:valeur ?empreinteActuelle .
        
        # Simuler évolution selon tendances saisonnières et approvisionnement
        BIND(
            IF(CONTAINS(LCASE(?nomAliment), "local") || CONTAINS(LCASE(?nomAliment), "bio"), ?empreinteActuelle * 0.8,
            IF(CONTAINS(LCASE(?nomAliment), "import") || CONTAINS(LCASE(?nomAliment), "exotique"), ?empreinteActuelle * 1.3,
            IF(CONTAINS(LCASE(?nomAliment), "saison"), ?empreinteActuelle * 0.9,
            IF(?empreinteActuelle > 20, ?empreinteActuelle * 1.15,
            ?empreinteActuelle * 1.05)))) AS ?nouvelleEmpreinteEstimee
        )
        
        # Calculer l'évolution de l'impact (%)
        BIND((?nouvelleEmpreinteEstimee - ?empreinteActuelle) / ?empreinteActuelle * 100 AS ?evolutionImpact)
        
        # Déterminer l'action requise
        BIND(
            IF(?evolutionImpact > 25, "Mise à jour urgente - Impact fortement augmenté",
            IF(?evolutionImpact > 15, "Mise à jour recommandée - Impact en hausse notable",
            IF(?evolutionImpact < -15, "Mise à jour positive - Impact significativement réduit",
            IF(?evolutionImpact < -5, "Mise à jour favorable - Impact réduit",
            IF(ABS(?evolutionImpact) > 3, "Ajustement mineur nécessaire",
            "Valeurs stables"))))) AS ?actionRequise
        )
        
        # Priorité de mise à jour
        BIND(
            IF(?evolutionImpact > 25, "URGENTE",
            IF(?evolutionImpact > 15, "HAUTE", 
            IF(ABS(?evolutionImpact) > 10, "MOYENNE",
            "FAIBLE"))) AS ?priorite
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?actionRequise != "Valeurs stables")
    }
    ORDER BY DESC(?evolutionImpact) ?empreinteActuelle
    """
    
    results = list(rdf_graph.query(query))
    print(f"Empreintes nécessitant mise à jour: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        actuelle = f"{float(row[2]):.1f}" if row[2] else "N/A"
        nouvelle = f"{float(row[3]):.1f}" if row[3] else "N/A"
        evolution = f"{float(row[4]):.1f}%" if row[4] else "N/A"
        action = row[5] if row[5] else "N/A"
        priorite = row[6] if row[6] else "N/A"
        
        print(f"  {i}. {nom} ({priorite})")
        print(f"     Actuelle: {actuelle} -> Nouvelle: {nouvelle} kg CO2/kg")
        print(f"     Evolution: {evolution}")
        print(f"     Action: {action}")
        print()
    
    return len(results)

def test_routine_read_corrected():
    """Test READ routine corrigé"""
    print("\n=== READ ROUTINE QUOTIDIENNE CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nomRoutine ?frequence ?duree ?coherenceScore ?recommandationAmelioration ?impactEstime
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine rdfs:label ?nomRoutine .
        ?routine ecobite:frequence ?frequence .
        ?routine ecobite:duree ?duree .
        
        # Calculer un score de cohérence basé sur fréquence et durée
        BIND(
            IF(?frequence = "quotidienne" && ?duree >= 30, 90,
            IF(?frequence = "quotidienne" && ?duree >= 15, 80,
            IF(?frequence = "hebdomadaire" && ?duree >= 60, 75,
            IF(?frequence = "hebdomadaire" && ?duree >= 30, 65,
            IF(?frequence = "occasionnelle" && ?duree >= 45, 50,
            40)))) AS ?coherenceScore
        )
        
        # Recommandations d'amélioration personnalisées
        BIND(
            IF(?coherenceScore >= 85, "Excellente routine - Maintenir et inspirer autres",
            IF(?coherenceScore >= 70, "Bonne routine - Optimiser timing ou intensité",
            IF(?coherenceScore >= 55, "Routine correcte - Augmenter fréquence ou durée",
            IF(?coherenceScore >= 40, "Routine insuffisante - Révision nécessaire",
            "Routine critique - Redéfinir complètement")))) AS ?recommandationAmelioration
        )
        
        # Estimer l'impact environnemental
        BIND(
            IF(?coherenceScore >= 80, "Impact élevé - Réduction 20-30% empreinte",
            IF(?coherenceScore >= 65, "Impact modéré - Réduction 15-20% empreinte",
            IF(?coherenceScore >= 50, "Impact faible - Réduction 10-15% empreinte",
            "Impact minimal - Réduction <10% empreinte"))) AS ?impactEstime
        )
    }
    ORDER BY DESC(?coherenceScore) ?nomRoutine
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines quotidiennes trouvées: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        frequence = row[2] if row[2] else "N/A"
        duree = f"{int(row[3])}" if row[3] else "N/A"
        score = f"{int(row[4])}" if row[4] else "N/A"
        recommandation = row[5] if row[5] else "N/A"
        impact = row[6] if row[6] else "N/A"
        
        print(f"  {i}. {nom}")
        print(f"     Fréquence: {frequence}, Durée: {duree} min")
        print(f"     Score cohérence: {score}")
        print(f"     Recommandation: {recommandation}")
        print(f"     Impact: {impact}")
        print()
    
    return len(results)

def test_empreinte_delete():
    """Test DELETE empreinte carbone"""
    print("\n=== DELETE EMPREINTE CARBONE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?empreinte ?nomAliment ?empreinteCarbone ?raisonSuppression ?actionRecommandee ?urgence
    WHERE {
        ?empreinte rdf:type ecobite:EmpreinteCarbone .
        ?empreinte rdfs:label ?nomAliment .
        ?empreinte ecobite:valeur ?empreinteCarbone .
        
        # Critères de suppression basés sur valeurs problématiques
        BIND(
            IF(?empreinteCarbone <= 0, "Valeur invalide (≤0)",
            IF(?empreinteCarbone > 100, "Valeur irréaliste (>100 kg CO2/kg)",
            IF(?empreinteCarbone > 50, "Valeur suspecte (>50 kg CO2/kg)",
            IF(CONTAINS(LCASE(?nomAliment), "test") || CONTAINS(LCASE(?nomAliment), "temp"), "Données de test",
            IF(STRLEN(?nomAliment) < 2, "Nom invalide",
            "Valeur correcte"))))) AS ?raisonSuppression
        )
        
        # Action recommandée selon le problème
        BIND(
            IF(?raisonSuppression = "Valeur invalide (≤0)", "Supprimer immédiatement - Données corrompues",
            IF(?raisonSuppression = "Valeur irréaliste (>100 kg CO2/kg)", "Supprimer - Erreur de saisie évidente",
            IF(?raisonSuppression = "Données de test", "Supprimer - Données temporaires",
            IF(?raisonSuppression = "Nom invalide", "Corriger nom ou supprimer",
            IF(?raisonSuppression != "Valeur correcte", "Vérifier et corriger si nécessaire",
            "Conserver"))))) AS ?actionRecommandee
        )
        
        # Niveau d'urgence
        BIND(
            IF(?empreinteCarbone <= 0 || ?empreinteCarbone > 100, "URGENTE",
            IF(?empreinteCarbone > 50, "HAUTE",
            IF(CONTAINS(?nomAliment, "test"), "MOYENNE",
            "FAIBLE"))) AS ?urgence
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?raisonSuppression != "Valeur correcte")
    }
    ORDER BY ?urgence DESC(?empreinteCarbone) ?nomAliment
    """
    
    results = list(rdf_graph.query(query))
    print(f"Empreintes à supprimer/corriger: {len(results)}")
    
    if len(results) == 0:
        print("EXCELLENT! Toutes les empreintes carbone sont valides.")
    else:
        for i, row in enumerate(results, 1):
            nom = row[1] if row[1] else "N/A"
            empreinte = f"{float(row[2]):.1f}" if row[2] else "N/A"
            raison = row[3] if row[3] else "N/A"
            action = row[4] if row[4] else "N/A"
            urgence = row[5] if row[5] else "N/A"
            
            print(f"  {i}. {nom} ({urgence})")
            print(f"     Empreinte: {empreinte} kg CO2/kg")
            print(f"     Problème: {raison}")
            print(f"     Action: {action}")
            print()
    
    return len(results)

def test_routine_delete():
    """Test DELETE routine quotidienne"""
    print("\n=== DELETE ROUTINE QUOTIDIENNE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nomRoutine ?frequence ?duree ?coherenceScore ?raisonSuppression ?actionRecommandee ?priorite
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine rdfs:label ?nomRoutine .
        ?routine ecobite:frequence ?frequence .
        ?routine ecobite:duree ?duree .
        
        OPTIONAL { ?routine ecobite:actif ?actif . }
        
        # Calculer score de cohérence
        BIND(
            IF(?frequence = "quotidienne" && ?duree >= 30, 90,
            IF(?frequence = "quotidienne" && ?duree >= 15, 80,
            IF(?frequence = "hebdomadaire" && ?duree >= 60, 75,
            IF(?frequence = "hebdomadaire" && ?duree >= 30, 65,
            40)))) AS ?coherenceScore
        )
        
        # Critères de suppression
        BIND(
            IF(BOUND(?actif) && ?actif = false, "Routine désactivée",
            IF(?duree <= 0, "Durée invalide",
            IF(?duree > 480, "Durée irréaliste (>8h)",
            IF(?coherenceScore < 30, "Routine inefficace - Score très faible",
            IF(CONTAINS(LCASE(?nomRoutine), "test") || CONTAINS(LCASE(?nomRoutine), "temp"), "Routine de test",
            IF(STRLEN(?nomRoutine) < 3, "Nom invalide",
            "Routine valide")))))) AS ?raisonSuppression
        )
        
        # Action recommandée
        BIND(
            IF(?raisonSuppression = "Routine désactivée", "Archiver - Routine abandonnée par utilisateur",
            IF(?raisonSuppression = "Durée invalide", "Supprimer - Données corrompues",
            IF(?raisonSuppression = "Routine de test", "Supprimer - Données temporaires",
            IF(?raisonSuppression = "Routine inefficace - Score très faible", "Réviser ou supprimer",
            IF(?raisonSuppression != "Routine valide", "Corriger les paramètres",
            "Conserver"))))) AS ?actionRecommandee
        )
        
        # Priorité d'action
        BIND(
            IF(?duree <= 0 || ?duree > 480, "URGENTE",
            IF(?coherenceScore < 30, "HAUTE",
            IF(BOUND(?actif) && ?actif = false, "MOYENNE",
            "FAIBLE"))) AS ?priorite
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?raisonSuppression != "Routine valide")
    }
    ORDER BY ?priorite DESC(?coherenceScore) ?nomRoutine
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines à supprimer/corriger: {len(results)}")
    
    if len(results) == 0:
        print("EXCELLENT! Toutes les routines sont valides.")
    else:
        for i, row in enumerate(results, 1):
            nom = row[1] if row[1] else "N/A"
            frequence = row[2] if row[2] else "N/A"
            duree = f"{int(row[3])}" if row[3] else "N/A"
            score = f"{int(row[4])}" if row[4] else "N/A"
            raison = row[5] if row[5] else "N/A"
            action = row[6] if row[6] else "N/A"
            priorite = row[7] if row[7] else "N/A"
            
            print(f"  {i}. {nom} ({priorite})")
            print(f"     Fréquence: {frequence}, Durée: {duree} min, Score: {score}")
            print(f"     Problème: {raison}")
            print(f"     Action: {action}")
            print()
    
    return len(results)

if __name__ == '__main__':
    print("=" * 80)
    print("TEST REQUETES DURABILITE + ROUTINE CORRIGEES")
    print("=" * 80)
    
    try:
        read_empreinte = test_empreinte_read_corrected()
        update_empreinte = test_empreinte_update_corrected()
        read_routine = test_routine_read_corrected()
        delete_empreinte = test_empreinte_delete()
        delete_routine = test_routine_delete()
        
        print("\n" + "=" * 80)
        print("RESUME FINAL")
        print("=" * 80)
        print(f"READ Empreintes carbone: {read_empreinte}")
        print(f"UPDATE Empreintes nécessaires: {update_empreinte}")
        print(f"READ Routines quotidiennes: {read_routine}")
        print(f"DELETE Empreintes problématiques: {delete_empreinte}")
        print(f"DELETE Routines problématiques: {delete_routine}")
        print("\nTOUTES LES REQUETES UPDATE/READ/DELETE FONCTIONNENT!")
        print("=" * 80)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
