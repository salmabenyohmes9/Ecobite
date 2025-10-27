#!/usr/bin/env python3
"""
Debug de la requête UPDATE aliments pour voir pourquoi elle ne fonctionne pas
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def debug_aliments_proprietes():
    """Voir les propriétés réelles des aliments"""
    print("=== DEBUG PROPRIETES ALIMENTS ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments trouvés: {len(results)}")
    
    complets = 0
    partiels = 0
    sans_calories = 0
    
    for row in results[:15]:
        nom = row[1] if row[1] else "N/A"
        calories = f"{float(row[2]):.0f}" if row[2] else "MANQUE"
        proteines = f"{float(row[3]):.1f}" if row[3] else "MANQUE"
        glucides = f"{float(row[4]):.1f}" if row[4] else "MANQUE"
        lipides = f"{float(row[5]):.1f}" if row[5] else "MANQUE"
        
        print(f"  - {nom}:")
        print(f"    Calories: {calories}, P: {proteines}g, G: {glucides}g, L: {lipides}g")
        
        if row[2] and row[3] and row[4] and row[5]:
            complets += 1
        elif row[2]:
            partiels += 1
        else:
            sans_calories += 1
    
    print(f"\nRESUME:")
    print(f"  Complets (4 valeurs): {complets}")
    print(f"  Partiels (calories seulement): {partiels}")
    print(f"  Sans calories: {sans_calories}")
    
    return complets, partiels, sans_calories

def test_requete_update_actuelle():
    """Tester la requête UPDATE actuelle"""
    print("\n=== TEST REQUETE UPDATE ACTUELLE ===")
    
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
    
    if len(results) == 0:
        print("PROBLEME: Aucun aliment trouvé nécessitant mise à jour")
        print("Cela signifie que tous les aliments sont 'corrects' selon les critères")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 60)
    print("DEBUG REQUETE UPDATE ALIMENTS")
    print("=" * 60)
    
    try:
        complets, partiels, sans_calories = debug_aliments_proprietes()
        update_count = test_requete_update_actuelle()
        
        print("\n" + "=" * 60)
        print("DIAGNOSTIC")
        print("=" * 60)
        print(f"Aliments complets: {complets}")
        print(f"Aliments partiels: {partiels}")
        print(f"Aliments sans calories: {sans_calories}")
        print(f"Aliments UPDATE trouvés: {update_count}")
        
        if partiels > 0 and update_count == 0:
            print("\nPROBLEME IDENTIFIE:")
            print("Il y a des aliments partiels mais la requête UPDATE ne les trouve pas")
            print("Les critères de filtrage sont trop restrictifs")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
