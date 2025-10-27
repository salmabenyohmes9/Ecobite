#!/usr/bin/env python3
"""
Debug des régimes dans RDF pour comprendre le problème
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph
from AlimentationNutrition.models import RegimeAlimentaire, Alimentation

def debug_regimes_django():
    """Voir les régimes dans Django"""
    print("=== REGIMES DANS DJANGO ===")
    
    regimes = RegimeAlimentaire.objects.all()
    print(f"Total régimes Django: {regimes.count()}")
    
    for regime in regimes[:10]:
        print(f"  - ID: {regime.id}, Nom: {regime.nom}")
        print(f"    Type: {regime.type_regime}")
        print(f"    Description: {regime.description}")
    
    alimentations = Alimentation.objects.all()
    print(f"\nTotal alimentations Django: {alimentations.count()}")
    
    for alim in alimentations[:10]:
        print(f"  - {alim.individu} -> {alim.regime.nom}")
        print(f"    Date début: {alim.date_debut}")
    
    return regimes.count(), alimentations.count()

def debug_regimes_rdf():
    """Voir ce qui existe dans RDF"""
    print("\n=== REGIMES DANS RDF ===")
    
    # 1. Chercher tous les régimes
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
    
    # 2. Chercher les alimentations
    query2 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?alimentation
    WHERE {
        ?alimentation rdf:type ecobite:Alimentation .
    }
    """
    
    results2 = list(rdf_graph.query(query2))
    print(f"Alimentations RDF: {len(results2)}")
    
    # 3. Voir toutes les classes disponibles
    query3 = """
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT DISTINCT ?type
    WHERE {
        ?subject rdf:type ?type .
    }
    """
    
    results3 = list(rdf_graph.query(query3))
    print(f"\nTypes RDF disponibles: {len(results3)}")
    for row in results3:
        if "ecobite" in str(row[0]):
            print(f"  - {row[0]}")
    
    return len(results1), len(results2)

if __name__ == '__main__':
    print("=" * 60)
    print("DEBUG REGIMES - POURQUOI LES REQUETES NE MARCHENT PAS")
    print("=" * 60)
    
    try:
        django_regimes, django_alim = debug_regimes_django()
        rdf_regimes, rdf_alim = debug_regimes_rdf()
        
        print("\n" + "=" * 60)
        print("DIAGNOSTIC")
        print("=" * 60)
        print(f"Django - Régimes: {django_regimes}, Alimentations: {django_alim}")
        print(f"RDF - Régimes: {rdf_regimes}, Alimentations: {rdf_alim}")
        
        if rdf_regimes == 0 and rdf_alim == 0:
            print("\nPROBLEME IDENTIFIE:")
            print("Les données Django ne sont PAS synchronisées vers RDF")
            print("Il faut synchroniser les régimes et alimentations")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
