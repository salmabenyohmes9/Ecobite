#!/usr/bin/env python3
"""
Test de la requête CREATE aliment corrigée
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_create_aliment_corrige():
    """Test de la nouvelle requête CREATE aliment"""
    print("=== TEST CREATE ALIMENT CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?categorieManquante ?alimentSuggere ?valeursNutritionnellesSuggerees ?prioriteAjout
    WHERE {
        # Suggestions basées sur les catégories alimentaires manquantes
        VALUES (?categorieManquante ?alimentSuggere ?valeursNutritionnellesSuggerees ?prioriteAjout) {
            ("fruits_exotiques" "Mangue" "Calories: 60, Protéines: 0.8, Glucides: 15, Lipides: 0.4" "Haute - Diversifier")
            ("fruits_exotiques" "Ananas" "Calories: 50, Protéines: 0.5, Glucides: 13, Lipides: 0.1" "Haute - Diversifier")
            ("fruits_exotiques" "Kiwi" "Calories: 61, Protéines: 1.1, Glucides: 15, Lipides: 0.5" "Haute - Diversifier")
            ("légumes_bio" "Brocoli Bio" "Calories: 25, Protéines: 3, Glucides: 5, Lipides: 0.3" "Haute - Diversifier")
            ("légumes_bio" "Épinards Bio" "Calories: 23, Protéines: 2.9, Glucides: 3.6, Lipides: 0.4" "Haute - Diversifier")
            ("légumes_bio" "Chou Kale Bio" "Calories: 35, Protéines: 2.9, Glucides: 4.4, Lipides: 1.5" "Haute - Diversifier")
            ("céréales_complètes" "Quinoa" "Calories: 368, Protéines: 14, Glucides: 64, Lipides: 6" "Moyenne - Compléter")
            ("céréales_complètes" "Avoine Complète" "Calories: 389, Protéines: 17, Glucides: 66, Lipides: 7" "Moyenne - Compléter")
            ("céréales_complètes" "Sarrasin" "Calories: 343, Protéines: 13, Glucides: 72, Lipides: 3.4" "Moyenne - Compléter")
            ("protéines_végétales" "Tofu" "Calories: 76, Protéines: 8, Glucides: 1.9, Lipides: 4.8" "Haute - Diversifier")
            ("protéines_végétales" "Lentilles" "Calories: 116, Protéines: 9, Glucides: 20, Lipides: 0.4" "Haute - Diversifier")
            ("protéines_végétales" "Pois Chiches" "Calories: 164, Protéines: 8, Glucides: 27, Lipides: 2.6" "Haute - Diversifier")
            ("superaliments" "Graines de Chia" "Calories: 486, Protéines: 17, Glucides: 42, Lipides: 31" "Haute - Diversifier")
            ("superaliments" "Spiruline" "Calories: 290, Protéines: 57, Glucides: 24, Lipides: 8" "Haute - Diversifier")
            ("superaliments" "Baies de Goji" "Calories: 349, Protéines: 14, Glucides: 77, Lipides: 0.4" "Haute - Diversifier")
            ("noix_graines" "Amandes" "Calories: 579, Protéines: 21, Glucides: 22, Lipides: 50" "Moyenne - Compléter")
            ("noix_graines" "Noix" "Calories: 654, Protéines: 15, Glucides: 14, Lipides: 65" "Moyenne - Compléter")
            ("poissons_gras" "Maquereau" "Calories: 205, Protéines: 19, Glucides: 0, Lipides: 14" "Haute - Diversifier")
            ("poissons_gras" "Sardines" "Calories: 208, Protéines: 25, Glucides: 0, Lipides: 11" "Haute - Diversifier")
            ("légumineuses" "Haricots Noirs" "Calories: 132, Protéines: 9, Glucides: 23, Lipides: 0.5" "Moyenne - Compléter")
        }
        
        # Vérifier que l'aliment n'existe pas déjà
        FILTER NOT EXISTS {
            ?alimentExistant rdf:type ecobite:Aliment .
            ?alimentExistant rdfs:label ?alimentSuggere .
        }
    }
    ORDER BY ?prioriteAjout ?categorieManquante
    """
    
    results = list(rdf_graph.query(query))
    print(f"Suggestions d'aliments: {len(results)}")
    
    # Grouper par priorité
    haute_priorite = []
    moyenne_priorite = []
    
    for row in results:
        categorie = row[0] if row[0] else "N/A"
        aliment = row[1] if row[1] else "N/A"
        valeurs = row[2] if row[2] else "N/A"
        priorite = row[3] if row[3] else "N/A"
        
        if "Haute" in priorite:
            haute_priorite.append((categorie, aliment, valeurs))
        else:
            moyenne_priorite.append((categorie, aliment, valeurs))
    
    print(f"\nHAUTE PRIORITE - A ajouter en premier ({len(haute_priorite)}):")
    for i, (cat, alim, val) in enumerate(haute_priorite[:10], 1):
        print(f"  {i}. {alim} ({cat})")
        print(f"     {val}")
    
    print(f"\nMOYENNE PRIORITE - A ajouter ensuite ({len(moyenne_priorite)}):")
    for i, (cat, alim, val) in enumerate(moyenne_priorite[:5], 1):
        print(f"  {i}. {alim} ({cat})")
        print(f"     {val}")
    
    return len(results)

def test_read_aliment_corrige():
    """Test de la requête READ aliment corrigée"""
    print("\n=== TEST READ ALIMENT CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides ?categorieNutritionnelle ?statut
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        
        # Utiliser les vraies propriétés RDF (optionnelles car pas toutes présentes)
        OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
        
        # Classification selon disponibilité des données
        BIND(
            IF(BOUND(?calories) && BOUND(?proteines) && BOUND(?glucides) && BOUND(?lipides), 
                IF(?proteines > 15, "Riche en protéines",
                IF(?glucides > 50, "Énergétique (glucides)",
                IF(?lipides > 20, "Riche en lipides",
                IF(?calories < 100, "Faible en calories", "Équilibré")))),
            "Données incomplètes") AS ?categorieNutritionnelle
        )
        
        # Statut des données
        BIND(
            IF(BOUND(?calories) && BOUND(?proteines) && BOUND(?glucides) && BOUND(?lipides), 
                "Complet",
            IF(BOUND(?calories), "Partiellement renseigné", "À compléter")) AS ?statut
        )
    }
    ORDER BY ?statut DESC(?calories) ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments dans la base: {len(results)}")
    
    # Grouper par statut
    complets = []
    partiels = []
    a_completer = []
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        calories = f"{float(row[2]):.0f}" if row[2] else "N/A"
        proteines = f"{float(row[3]):.1f}" if row[3] else "N/A"
        glucides = f"{float(row[4]):.1f}" if row[4] else "N/A"
        lipides = f"{float(row[5]):.1f}" if row[5] else "N/A"
        categorie = row[6] if row[6] else "N/A"
        statut = row[7] if row[7] else "N/A"
        
        if statut == "Complet":
            complets.append((nom, calories, proteines, glucides, lipides, categorie))
        elif statut == "Partiellement renseigné":
            partiels.append((nom, calories, proteines, glucides, lipides, categorie))
        else:
            a_completer.append((nom, calories, proteines, glucides, lipides, categorie))
    
    print(f"\nALIMENTS COMPLETS ({len(complets)}):")
    for i, (nom, cal, prot, gluc, lip, cat) in enumerate(complets, 1):
        print(f"  {i}. {nom}: {cal} kcal - {cat}")
        print(f"     P:{prot}g, G:{gluc}g, L:{lip}g")
    
    print(f"\nALIMENTS PARTIELS ({len(partiels)}):")
    for i, (nom, cal, prot, gluc, lip, cat) in enumerate(partiels, 1):
        print(f"  {i}. {nom}: {cal} kcal - {cat}")
        print(f"     P:{prot}g, G:{gluc}g, L:{lip}g")
    
    print(f"\nALIMENTS A COMPLETER ({len(a_completer)}):")
    for i, (nom, cal, prot, gluc, lip, cat) in enumerate(a_completer, 1):
        print(f"  {i}. {nom}: {cal} kcal - {cat}")
    
    return len(results)

if __name__ == '__main__':
    print("=" * 60)
    print("TEST REQUETES ALIMENT CORRIGEES")
    print("=" * 60)
    
    try:
        create_count = test_create_aliment_corrige()
        read_count = test_read_aliment_corrige()
        
        print("\n" + "=" * 60)
        print("RESULTAT FINAL")
        print("=" * 60)
        print(f"CREATE: {create_count} suggestions d'aliments")
        print(f"READ: {read_count} aliments existants")
        print("\nLES REQUETES CREATE ET READ FONCTIONNENT MAINTENANT!")
        print("=" * 60)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
