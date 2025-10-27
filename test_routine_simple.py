#!/usr/bin/env python3
"""
Test simple des routines quotidiennes
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_routine_simple():
    """Test simple des routines"""
    print("=== TEST ROUTINE SIMPLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nomRoutine ?frequence ?duree
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine rdfs:label ?nomRoutine .
        ?routine ecobite:frequence ?frequence .
        ?routine ecobite:duree ?duree .
    }
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines trouvées: {len(results)}")
    
    for i, row in enumerate(results, 1):
        nom = row[1] if row[1] else "N/A"
        frequence = row[2] if row[2] else "N/A"
        duree = f"{int(row[3])}" if row[3] else "N/A"
        
        print(f"  {i}. {nom}")
        print(f"     Fréquence: {frequence}, Durée: {duree} min")
    
    return len(results)

def test_delete_routines():
    """Test DELETE routines avec requête simplifiée"""
    print("\n=== DELETE ROUTINES SIMPLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?nomRoutine ?frequence ?duree
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine rdfs:label ?nomRoutine .
        ?routine ecobite:frequence ?frequence .
        ?routine ecobite:duree ?duree .
        
        # Filtrer les routines problématiques
        FILTER(?duree <= 0 || ?duree > 480 || CONTAINS(LCASE(?nomRoutine), "test"))
    }
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines problématiques: {len(results)}")
    
    if len(results) == 0:
        print("EXCELLENT! Toutes les routines sont valides.")
    else:
        for i, row in enumerate(results, 1):
            nom = row[1] if row[1] else "N/A"
            frequence = row[2] if row[2] else "N/A"
            duree = f"{int(row[3])}" if row[3] else "N/A"
            
            print(f"  {i}. {nom}")
            print(f"     Fréquence: {frequence}, Durée: {duree} min")
            
            duree_val = int(row[3]) if row[3] else 0
            if duree_val <= 0:
                print(f"     PROBLEME: Durée invalide (≤0)")
            elif duree_val > 480:
                print(f"     PROBLEME: Durée irréaliste (>8h)")
            elif "test" in nom.lower():
                print(f"     PROBLEME: Routine de test")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 60)
    print("TEST ROUTINES QUOTIDIENNES SIMPLE")
    print("=" * 60)
    
    try:
        routine_count = test_routine_simple()
        delete_count = test_delete_routines()
        
        print(f"\n" + "=" * 60)
        print("RESULTAT")
        print("=" * 60)
        print(f"Routines trouvées: {routine_count}")
        print(f"Routines problématiques: {delete_count}")
        
        if routine_count > 0:
            print("SUCCESS! Les requêtes routines fonctionnent!")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
