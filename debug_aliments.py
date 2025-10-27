#!/usr/bin/env python3
"""
Debug des aliments dans la base RDF
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def debug_aliments_rdf():
    """Débugger les aliments dans RDF"""
    print("=== DEBUG ALIMENTS RDF ===")
    
    # 1. Chercher tous les aliments
    query1 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?aliment ?nom
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
    }
    """
    
    results1 = list(rdf_graph.query(query1))
    print(f"1. Aliments avec nom: {len(results1)}")
    for i, row in enumerate(results1[:5], 1):
        print(f"   {i}. {row[1]} ({row[0]})")
    
    # 2. Chercher aliments avec calories
    query2 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?aliment ?nom ?calories
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        ?aliment ecobite:calories ?calories .
    }
    """
    
    results2 = list(rdf_graph.query(query2))
    print(f"\n2. Aliments avec calories: {len(results2)}")
    for i, row in enumerate(results2[:5], 1):
        print(f"   {i}. {row[1]}: {row[2]} kcal")
    
    # 3. Chercher aliments avec toutes les propriétés nutritionnelles
    query3 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        ?aliment ecobite:calories ?calories .
        ?aliment ecobite:protéines ?proteines .
        ?aliment ecobite:glucides ?glucides .
        ?aliment ecobite:lipides ?lipides .
    }
    """
    
    results3 = list(rdf_graph.query(query3))
    print(f"\n3. Aliments avec toutes propriétés: {len(results3)}")
    for i, row in enumerate(results3[:5], 1):
        print(f"   {i}. {row[1]}: {row[2]} kcal, P:{row[3]}g, G:{row[4]}g, L:{row[5]}g")
    
    # 4. Chercher toutes les propriétés disponibles pour les aliments
    query4 = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT DISTINCT ?propriete
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment ?propriete ?valeur .
    }
    """
    
    results4 = list(rdf_graph.query(query4))
    print(f"\n4. Propriétés disponibles pour aliments: {len(results4)}")
    for i, row in enumerate(results4, 1):
        print(f"   {i}. {row[0]}")
    
    return results1, results2, results3

def debug_aliments_django():
    """Débugger les aliments dans Django"""
    print("\n=== DEBUG ALIMENTS DJANGO ===")
    
    from AlimentationNutrition.models import Aliment
    
    aliments = Aliment.objects.all()
    print(f"Aliments Django: {aliments.count()}")
    
    for i, aliment in enumerate(aliments[:5], 1):
        print(f"   {i}. {aliment.nom}: {aliment.calories_aliment} kcal")
        print(f"      P:{aliment.proteines}g, G:{aliment.glucides}g, L:{aliment.lipides}g")
    
    return aliments

def creer_requete_create_corrigee():
    """Créer une requête CREATE corrigée pour les aliments"""
    print("\n=== REQUETE CREATE CORRIGEE ===")
    
    # Version simplifiée qui suggère des aliments à ajouter
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?categorieManquante ?alimentSuggere ?valeursNutritionnellesSuggerees
    WHERE {
        # Suggestions basées sur les catégories alimentaires manquantes
        VALUES (?categorieManquante ?alimentSuggere ?valeursNutritionnellesSuggerees) {
            ("fruits_exotiques" "Mangue" "Calories: 60, Protéines: 0.8, Glucides: 15, Lipides: 0.4")
            ("fruits_exotiques" "Ananas" "Calories: 50, Protéines: 0.5, Glucides: 13, Lipides: 0.1")
            ("légumes_bio" "Brocoli Bio" "Calories: 25, Protéines: 3, Glucides: 5, Lipides: 0.3")
            ("légumes_bio" "Épinards Bio" "Calories: 23, Protéines: 2.9, Glucides: 3.6, Lipides: 0.4")
            ("céréales_complètes" "Quinoa" "Calories: 368, Protéines: 14, Glucides: 64, Lipides: 6")
            ("céréales_complètes" "Avoine Complète" "Calories: 389, Protéines: 17, Glucides: 66, Lipides: 7")
            ("protéines_végétales" "Tofu" "Calories: 76, Protéines: 8, Glucides: 1.9, Lipides: 4.8")
            ("protéines_végétales" "Lentilles" "Calories: 116, Protéines: 9, Glucides: 20, Lipides: 0.4")
            ("superaliments" "Graines de Chia" "Calories: 486, Protéines: 17, Glucides: 42, Lipides: 31")
            ("superaliments" "Spiruline" "Calories: 290, Protéines: 57, Glucides: 24, Lipides: 8")
        }
        
        # Vérifier que l'aliment n'existe pas déjà
        FILTER NOT EXISTS {
            ?alimentExistant rdf:type ecobite:Aliment .
            ?alimentExistant rdfs:label ?alimentSuggere .
        }
    }
    ORDER BY ?categorieManquante
    """
    
    results = list(rdf_graph.query(query))
    print(f"Suggestions d'aliments à créer: {len(results)}")
    
    for i, row in enumerate(results, 1):
        categorie = row[0] if row[0] else "N/A"
        aliment = row[1] if row[1] else "N/A"
        valeurs = row[2] if row[2] else "N/A"
        print(f"   {i}. Catégorie: {categorie}")
        print(f"      Aliment: {aliment}")
        print(f"      Valeurs: {valeurs}")
        print()
    
    return results

if __name__ == '__main__':
    print("=" * 60)
    print("DEBUG ALIMENTS - POURQUOI CREATE NE FONCTIONNE PAS")
    print("=" * 60)
    
    try:
        # Debug RDF
        rdf_aliments, rdf_calories, rdf_complet = debug_aliments_rdf()
        
        # Debug Django
        django_aliments = debug_aliments_django()
        
        # Créer requête corrigée
        suggestions = creer_requete_create_corrigee()
        
        print("\n" + "=" * 60)
        print("DIAGNOSTIC")
        print("=" * 60)
        print(f"Aliments RDF avec nom: {len(rdf_aliments)}")
        print(f"Aliments RDF avec calories: {len(rdf_calories)}")
        print(f"Aliments RDF complets: {len(rdf_complet)}")
        print(f"Aliments Django: {django_aliments.count()}")
        print(f"Suggestions générées: {len(suggestions)}")
        
        if len(rdf_complet) == 0:
            print("\nPROBLEME IDENTIFIE:")
            print("Les aliments RDF n'ont pas les propriétés nutritionnelles")
            print("(calories, protéines, glucides, lipides)")
            print("La requête CREATE originale ne peut pas fonctionner")
            print("\nSOLUTION: Utiliser la requête CREATE corrigée")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
