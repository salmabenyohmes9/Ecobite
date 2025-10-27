#!/usr/bin/env python3
"""
Test simple de la requête ALIMENT UPDATE corrigée
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_aliment_update_simple():
    """Test simple de la requête UPDATE"""
    print("=== TEST ALIMENT UPDATE SIMPLE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?nom ?caloriesActuelles ?proteines ?glucides ?lipides ?problemeDetecte ?actionRequise ?priorite
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        
        OPTIONAL { ?aliment ecobite:caloriesAliment ?caloriesActuelles . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
        
        BIND(
            IF(!BOUND(?caloriesActuelles), "Calories manquantes",
            IF(?caloriesActuelles <= 0, "Calories invalides",
            IF(?caloriesActuelles > 1000, "Calories excessives",
            IF(BOUND(?proteines) && ?proteines < 0, "Proteines negatives",
            IF(BOUND(?glucides) && ?glucides < 0, "Glucides negatifs",
            IF(BOUND(?lipides) && ?lipides < 0, "Lipides negatifs",
            IF(BOUND(?proteines) && ?proteines > 100, "Proteines excessives",
            IF(BOUND(?glucides) && ?glucides > 100, "Glucides excessifs",
            IF(BOUND(?lipides) && ?lipides > 100, "Lipides excessifs",
            IF(!BOUND(?proteines) || !BOUND(?glucides) || !BOUND(?lipides), "Valeurs incompletes",
            "Valeurs correctes")))))))))) AS ?problemeDetecte
        )
        
        BIND(
            IF(?problemeDetecte = "Calories manquantes", "Ajouter calories",
            IF(?problemeDetecte = "Calories invalides", "Corriger calories URGENT",
            IF(?problemeDetecte = "Proteines negatives", "Corriger proteines",
            IF(?problemeDetecte = "Glucides negatifs", "Corriger glucides",
            IF(?problemeDetecte = "Lipides negatifs", "Corriger lipides",
            IF(CONTAINS(?problemeDetecte, "excessives") || CONTAINS(?problemeDetecte, "excessifs"), "Verifier valeurs",
            IF(?problemeDetecte = "Valeurs incompletes", "Completer donnees",
            "Maintenir"))))))) AS ?actionRequise
        )
        
        BIND(
            IF(?problemeDetecte = "Calories invalides", "URGENTE",
            IF(CONTAINS(?problemeDetecte, "negatifs") || CONTAINS(?problemeDetecte, "negatives"), "HAUTE",
            IF(CONTAINS(?problemeDetecte, "excessives") || CONTAINS(?problemeDetecte, "excessifs"), "MOYENNE",
            IF(?problemeDetecte = "Calories manquantes", "HAUTE",
            "FAIBLE")))) AS ?priorite
        )
        
        FILTER(?problemeDetecte != "Valeurs correctes")
    }
    ORDER BY ?priorite DESC(?caloriesActuelles) ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments necessitant mise a jour: {len(results)}")
    
    urgente = 0
    haute = 0
    moyenne = 0
    faible = 0
    
    for i, row in enumerate(results, 1):
        nom = row[0] if row[0] else "N/A"
        calories = f"{float(row[1]):.0f}" if row[1] else "N/A"
        proteines = f"{float(row[2]):.1f}" if row[2] else "N/A"
        glucides = f"{float(row[3]):.1f}" if row[3] else "N/A"
        lipides = f"{float(row[4]):.1f}" if row[4] else "N/A"
        probleme = row[5] if row[5] else "N/A"
        action = row[6] if row[6] else "N/A"
        priorite = row[7] if row[7] else "N/A"
        
        print(f"  {i}. {nom} ({priorite})")
        print(f"     Valeurs: {calories} kcal, P:{proteines}g, G:{glucides}g, L:{lipides}g")
        print(f"     Probleme: {probleme}")
        print(f"     Action: {action}")
        print()
        
        if priorite == "URGENTE":
            urgente += 1
        elif priorite == "HAUTE":
            haute += 1
        elif priorite == "MOYENNE":
            moyenne += 1
        else:
            faible += 1
    
    print(f"RESUME PAR PRIORITE:")
    print(f"  URGENTE: {urgente}")
    print(f"  HAUTE: {haute}")
    print(f"  MOYENNE: {moyenne}")
    print(f"  FAIBLE: {faible}")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 60)
    print("TEST REQUETE UPDATE ALIMENTS - VERSION SIMPLE")
    print("=" * 60)
    
    try:
        count = test_aliment_update_simple()
        
        print("\n" + "=" * 60)
        print("RESULTAT")
        print("=" * 60)
        print(f"Total aliments a corriger: {count}")
        
        if count > 0:
            print("SUCCESS! La requete UPDATE fonctionne maintenant!")
            print("Elle detecte les vrais problemes nutritionnels.")
        else:
            print("Toutes les valeurs nutritionnelles sont correctes!")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
