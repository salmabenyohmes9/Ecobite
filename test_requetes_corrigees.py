#!/usr/bin/env python3
"""
Test spécifique des requêtes corrigées
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_aliment_update_corrige():
    """Test de la requête ALIMENT UPDATE corrigée"""
    print("=== TEST ALIMENT UPDATE CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?caloriesActuelles ?actionRequise ?valeursManquantes
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        
        # Utiliser les vraies propriétés RDF
        OPTIONAL { ?aliment ecobite:caloriesAliment ?caloriesActuelles . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
        
        # Identifier les valeurs manquantes
        BIND(
            CONCAT(
                IF(!BOUND(?caloriesActuelles), "Calories ", ""),
                IF(!BOUND(?proteines), "Protéines ", ""),
                IF(!BOUND(?glucides), "Glucides ", ""),
                IF(!BOUND(?lipides), "Lipides ", "")
            ) AS ?valeursManquantes
        )
        
        # Déterminer l'action requise
        BIND(
            IF(!BOUND(?caloriesActuelles), "Ajouter calories - Priorité haute",
            IF(!BOUND(?proteines) || !BOUND(?glucides) || !BOUND(?lipides), 
                "Compléter valeurs nutritionnelles",
            IF(?caloriesActuelles > 1000, "Vérifier calories excessives",
            IF(?caloriesActuelles <= 0, "Corriger calories invalides",
            "Valeurs correctes")))) AS ?actionRequise
        )
        
        # Filtrer seulement ceux nécessitant une action
        FILTER(?actionRequise != "Valeurs correctes")
    }
    ORDER BY ?actionRequise DESC(?caloriesActuelles)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments nécessitant mise à jour: {len(results)}")
    
    for i, row in enumerate(results[:10], 1):
        nom = row[1] if row[1] else "N/A"
        calories = f"{float(row[2]):.0f}" if row[2] else "N/A"
        action = row[3] if row[3] else "N/A"
        manquantes = row[4] if row[4] else "N/A"
        
        print(f"  {i}. {nom}: {calories} kcal")
        print(f"     Action: {action}")
        print(f"     Manquantes: {manquantes}")
    
    return len(results)

def test_regime_read_simple():
    """Test simple pour voir les régimes existants"""
    print("\n=== TEST REGIME READ SIMPLE ===")
    
    # D'abord voir ce qui existe vraiment
    query1 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?regime ?nom
    WHERE {
        ?regime rdf:type ecobite:RégimeAlimentaire .
        ?regime rdfs:label ?nom .
    }
    """
    
    results1 = list(rdf_graph.query(query1))
    print(f"Régimes RDF directs: {len(results1)}")
    for row in results1[:5]:
        print(f"  - {row[1]} ({row[0]})")
    
    # Ensuite voir les alimentations
    query2 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?alimentation ?individu ?regime
    WHERE {
        ?alimentation rdf:type ecobite:Alimentation .
        OPTIONAL { ?alimentation ecobite:individu ?individu . }
        OPTIONAL { ?alimentation ecobite:regime ?regime . }
    }
    """
    
    results2 = list(rdf_graph.query(query2))
    print(f"Alimentations RDF: {len(results2)}")
    for row in results2[:5]:
        print(f"  - Alimentation: {row[0]}")
        print(f"    Individu: {row[1] if row[1] else 'N/A'}")
        print(f"    Régime: {row[2] if row[2] else 'N/A'}")
    
    return len(results1), len(results2)

def test_activite_delete_simple():
    """Test simple pour les activités à supprimer"""
    print("\n=== TEST ACTIVITE DELETE SIMPLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?activite ?individuNom ?duree ?calories
    WHERE {
        ?activite rdf:type ecobite:ActiviteExercice .
        ?activite ecobite:effectuéPar ?individu .
        ?individu rdfs:label ?individuNom .
        ?activite ecobite:duréeExercice ?duree .
        ?activite ecobite:caloriesBrûlées ?calories .
        
        # Chercher des valeurs suspectes
        FILTER(?duree <= 0 || ?calories <= 0 || ?duree > 480 || ?calories > 3000 || ?duree < 1)
    }
    """
    
    results = list(rdf_graph.query(query))
    print(f"Activités suspectes: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        duree = f"{float(row[2]):.0f}" if row[2] else "N/A"
        calories = f"{float(row[3]):.0f}" if row[3] else "N/A"
        
        print(f"  {i}. {nom}: {duree}min, {calories} cal")
        
        # Identifier le problème
        duree_val = float(row[2]) if row[2] else 0
        calories_val = float(row[3]) if row[3] else 0
        
        problemes = []
        if duree_val <= 0:
            problemes.append("Durée ≤ 0")
        if calories_val <= 0:
            problemes.append("Calories ≤ 0")
        if duree_val > 480:
            problemes.append("Durée > 8h")
        if calories_val > 3000:
            problemes.append("Calories > 3000")
        if duree_val < 1:
            problemes.append("Durée < 1min")
        
        print(f"     Problèmes: {', '.join(problemes)}")
    
    return len(results)

def test_type_exercice_delete_simple():
    """Test simple pour les types d'exercice à supprimer"""
    print("\n=== TEST TYPE EXERCICE DELETE SIMPLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?typeExercice ?nom ?utilisationsTotal
    WHERE {
        ?typeExercice rdf:type ecobite:TypeExercice .
        ?typeExercice rdfs:label ?nom .
        
        # Compter les utilisations
        OPTIONAL {
            SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsTotal) WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:utilise ?typeExercice .
            }
            GROUP BY ?typeExercice
        }
        
        BIND(IF(BOUND(?utilisationsTotal), ?utilisationsTotal, 0) AS ?utilisationsTotal)
        
        # Filtrer ceux avec peu d'utilisations ou problèmes
        FILTER(?utilisationsTotal <= 1 || CONTAINS(?nom, "test") || STRLEN(?nom) < 3)
    }
    ORDER BY ?utilisationsTotal
    """
    
    results = list(rdf_graph.query(query))
    print(f"Types d'exercice à évaluer: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        utilisations = f"{int(row[2])}" if row[2] else "0"
        
        print(f"  {i}. {nom}: {utilisations} utilisations")
        
        # Identifier le problème
        if int(row[2]) == 0:
            print(f"     Problème: Jamais utilisé")
        elif int(row[2]) == 1:
            print(f"     Problème: Une seule utilisation")
        elif "test" in nom.lower():
            print(f"     Problème: Données de test")
        elif len(nom) < 3:
            print(f"     Problème: Nom trop court")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 60)
    print("TEST SPECIFIQUE DES REQUETES CORRIGEES")
    print("=" * 60)
    
    try:
        aliment_count = test_aliment_update_corrige()
        regime_direct, regime_alim = test_regime_read_simple()
        activite_count = test_activite_delete_simple()
        type_count = test_type_exercice_delete_simple()
        
        print("\n" + "=" * 60)
        print("RESUME")
        print("=" * 60)
        print(f"Aliments à mettre à jour: {aliment_count}")
        print(f"Régimes directs RDF: {regime_direct}")
        print(f"Alimentations RDF: {regime_alim}")
        print(f"Activités suspectes: {activite_count}")
        print(f"Types exercice à évaluer: {type_count}")
        
        if aliment_count == 0 and regime_direct == 0 and activite_count == 0 and type_count == 0:
            print("\nTOUTES LES DONNEES SONT PROPRES!")
            print("Les requêtes DELETE ne trouvent rien à supprimer (c'est normal)")
        else:
            print(f"\n{aliment_count + activite_count + type_count} éléments nécessitent attention")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
