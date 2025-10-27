#!/usr/bin/env python3
"""
Debug des problèmes dans les requêtes Durabilité + Routine
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_empreinte_read_actuelle():
    """Test de la requête READ empreinte actuelle"""
    print("=== TEST READ EMPREINTE ACTUELLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nomAliment ?empreinteCarbone ?scoreDurabilite ?categorieImpact ?recommandationUsage
    WHERE {
        ?empreinte rdf:type ecobite:EmpreinteCarbone .
        ?empreinte ecobite:aliment ?aliment .
        ?empreinte ecobite:valeur ?empreinteCarbone .
        ?aliment rdfs:label ?nomAliment .
        
        # Calculer le score de durabilité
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
        
        # Recommandation d'usage
        BIND(
            IF(?empreinteCarbone <= 1, "Consommation libre - Excellent choix",
            IF(?empreinteCarbone <= 5, "Consommation régulière recommandée",
            IF(?empreinteCarbone <= 15, "Consommation modérée conseillée",
            IF(?empreinteCarbone <= 30, "Consommation occasionnelle",
            "Limiter fortement - Chercher alternatives")))) AS ?recommandationUsage
        )
    }
    ORDER BY DESC(?empreinteCarbone) ?nomAliment
    """
    
    results = list(rdf_graph.query(query))
    print(f"Empreintes carbone trouvées: {len(results)}")
    
    if len(results) == 0:
        print("PROBLEME: Aucune empreinte carbone trouvée dans RDF")
        print("Les données EmpreinteCarbone ne sont pas synchronisées")
    else:
        for i, row in enumerate(results[:5], 1):
            print(f"  {i}. {row[1]}: {row[2]} kg CO2/kg")
    
    return len(results)

def test_routine_read_actuelle():
    """Test de la requête READ routine actuelle"""
    print("\n=== TEST READ ROUTINE ACTUELLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?routine ?individuNom ?nomRoutine ?frequence ?duree ?coherenceScore
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine ecobite:individu ?individu .
        ?individu rdfs:label ?individuNom .
        ?routine rdfs:label ?nomRoutine .
        ?routine ecobite:frequence ?frequence .
        ?routine ecobite:duree ?duree .
        
        # Calculer un score de cohérence
        BIND(
            IF(?frequence = "quotidienne" && ?duree >= 30, 90,
            IF(?frequence = "quotidienne" && ?duree >= 15, 80,
            IF(?frequence = "hebdomadaire" && ?duree >= 60, 75,
            50))) AS ?coherenceScore
        )
    }
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routines quotidiennes trouvées: {len(results)}")
    
    if len(results) == 0:
        print("PROBLEME: Aucune routine quotidienne trouvée dans RDF")
        print("Les données RoutineQuotidienne ne sont pas synchronisées")
    
    return len(results)

def check_available_data():
    """Vérifier quelles données sont disponibles"""
    print("\n=== VERIFICATION DONNEES DISPONIBLES ===")
    
    # Types disponibles
    query_types = """
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    SELECT DISTINCT ?type
    WHERE {
        ?subject rdf:type ?type .
    }
    """
    
    types = list(rdf_graph.query(query_types))
    print(f"Types RDF disponibles: {len(types)}")
    
    ecobite_types = [str(row[0]) for row in types if "ecobite" in str(row[0])]
    print("Types EcoBites:")
    for t in sorted(ecobite_types):
        print(f"  - {t}")
    
    # Compter par type
    for type_name in ["EmpreinteCarbone", "RoutineQuotidienne", "DurabiliteLifestyle"]:
        query_count = f"""
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        SELECT (COUNT(?item) AS ?count)
        WHERE {{
            ?item rdf:type ecobite:{type_name} .
        }}
        """
        
        result = list(rdf_graph.query(query_count))
        count = int(result[0][0]) if result and result[0][0] else 0
        print(f"{type_name}: {count} instances")

if __name__ == '__main__':
    print("=" * 60)
    print("DEBUG REQUETES DURABILITE + ROUTINE")
    print("=" * 60)
    
    try:
        empreinte_count = test_empreinte_read_actuelle()
        routine_count = test_routine_read_actuelle()
        check_available_data()
        
        print("\n" + "=" * 60)
        print("DIAGNOSTIC")
        print("=" * 60)
        print(f"Empreintes carbone RDF: {empreinte_count}")
        print(f"Routines quotidiennes RDF: {routine_count}")
        
        if empreinte_count == 0 and routine_count == 0:
            print("\nPROBLEME IDENTIFIE:")
            print("Les données Django ne sont PAS synchronisées vers RDF")
            print("Il faut créer des requêtes qui fonctionnent sans synchronisation")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
