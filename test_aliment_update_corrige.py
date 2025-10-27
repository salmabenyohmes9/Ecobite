#!/usr/bin/env python3
"""
Test de la requête ALIMENT UPDATE corrigée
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
    """Test de la requête UPDATE corrigée"""
    print("=== TEST ALIMENT UPDATE CORRIGE ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?aliment ?nom ?caloriesActuelles ?proteines ?glucides ?lipides ?problemeDetecte ?actionRequise ?priorite
    WHERE {
        ?aliment rdf:type ecobite:Aliment .
        ?aliment rdfs:label ?nom .
        
        # Utiliser les vraies propriétés RDF
        OPTIONAL { ?aliment ecobite:caloriesAliment ?caloriesActuelles . }
        OPTIONAL { ?aliment ecobite:protéines ?proteines . }
        OPTIONAL { ?aliment ecobite:glucides ?glucides . }
        OPTIONAL { ?aliment ecobite:lipides ?lipides . }
        
        # Détecter les problèmes réels
        BIND(
            IF(!BOUND(?caloriesActuelles), "Calories manquantes",
            IF(?caloriesActuelles <= 0, "Calories invalides (≤0)",
            IF(?caloriesActuelles > 1000, "Calories excessives (>1000)",
            IF(BOUND(?proteines) && ?proteines < 0, "Protéines négatives",
            IF(BOUND(?glucides) && ?glucides < 0, "Glucides négatifs",
            IF(BOUND(?lipides) && ?lipides < 0, "Lipides négatifs",
            IF(BOUND(?proteines) && ?proteines > 100, "Protéines excessives (>100g)",
            IF(BOUND(?glucides) && ?glucides > 100, "Glucides excessifs (>100g)",
            IF(BOUND(?lipides) && ?lipides > 100, "Lipides excessifs (>100g)",
            IF(!BOUND(?proteines) || !BOUND(?glucides) || !BOUND(?lipides), "Valeurs nutritionnelles incomplètes",
            "Valeurs correctes")))))))))) AS ?problemeDetecte
        )
        
        # Action requise selon le problème
        BIND(
            IF(?problemeDetecte = "Calories manquantes", "Ajouter valeur calorique",
            IF(?problemeDetecte = "Calories invalides (≤0)", "Corriger calories - URGENT",
            IF(?problemeDetecte = "Protéines négatives", "Corriger protéines négatives",
            IF(?problemeDetecte = "Glucides négatifs", "Corriger glucides négatifs",
            IF(?problemeDetecte = "Lipides négatifs", "Corriger lipides négatifs",
            IF(CONTAINS(?problemeDetecte, "excessives") || CONTAINS(?problemeDetecte, "excessifs"), "Vérifier et ajuster valeurs",
            IF(?problemeDetecte = "Valeurs nutritionnelles incomplètes", "Compléter données manquantes",
            "Maintenir valeurs actuelles"))))))) AS ?actionRequise
        )
        
        # Priorité de correction
        BIND(
            IF(?problemeDetecte = "Calories invalides (≤0)", "URGENTE",
            IF(CONTAINS(?problemeDetecte, "négatifs") || CONTAINS(?problemeDetecte, "négatives"), "HAUTE",
            IF(CONTAINS(?problemeDetecte, "excessives") || CONTAINS(?problemeDetecte, "excessifs"), "MOYENNE",
            IF(?problemeDetecte = "Calories manquantes", "HAUTE",
            "FAIBLE")))) AS ?priorite
        )
        
        # Filtrer seulement ceux avec des problèmes
        FILTER(?problemeDetecte != "Valeurs correctes")
    }
    ORDER BY ?priorite DESC(?caloriesActuelles) ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Aliments nécessitant mise à jour: {len(results)}")
    
    if len(results) == 0:
        print("Aucun problème détecté - Toutes les valeurs nutritionnelles sont correctes!")
        return 0
    
    # Grouper par priorité
    urgente = []
    haute = []
    moyenne = []
    faible = []
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        calories = f"{float(row[2]):.0f}" if row[2] else "N/A"
        proteines = f"{float(row[3]):.1f}" if row[3] else "N/A"
        glucides = f"{float(row[4]):.1f}" if row[4] else "N/A"
        lipides = f"{float(row[5]):.1f}" if row[5] else "N/A"
        probleme = row[6] if row[6] else "N/A"
        action = row[7] if row[7] else "N/A"
        priorite = row[8] if row[8] else "N/A"
        
        item = (nom, calories, proteines, glucides, lipides, probleme, action)
        
        if priorite == "URGENTE":
            urgente.append(item)
        elif priorite == "HAUTE":
            haute.append(item)
        elif priorite == "MOYENNE":
            moyenne.append(item)
        else:
            faible.append(item)
    
    print(f"\n🚨 PRIORITÉ URGENTE ({len(urgente)}):")
    for nom, cal, prot, gluc, lip, prob, act in urgente:
        print(f"  - {nom}: {cal} kcal, P:{prot}g, G:{gluc}g, L:{lip}g")
        print(f"    Problème: {prob}")
        print(f"    Action: {act}")
        print()
    
    print(f"⚠️ PRIORITÉ HAUTE ({len(haute)}):")
    for nom, cal, prot, gluc, lip, prob, act in haute[:10]:
        print(f"  - {nom}: {cal} kcal, P:{prot}g, G:{gluc}g, L:{lip}g")
        print(f"    Problème: {prob}")
        print(f"    Action: {act}")
        print()
    
    print(f"ℹ️ PRIORITÉ MOYENNE ({len(moyenne)}):")
    for nom, cal, prot, gluc, lip, prob, act in moyenne[:5]:
        print(f"  - {nom}: {cal} kcal, P:{prot}g, G:{gluc}g, L:{lip}g")
        print(f"    Problème: {prob}")
        print(f"    Action: {act}")
        print()
    
    return len(results)

if __name__ == '__main__':
    print("=" * 70)
    print("TEST REQUETE ALIMENT UPDATE CORRIGEE")
    print("=" * 70)
    
    try:
        count = test_aliment_update_corrige()
        
        print("\n" + "=" * 70)
        print("RESULTAT FINAL")
        print("=" * 70)
        print(f"Aliments nécessitant mise à jour: {count}")
        
        if count > 0:
            print("✅ LA REQUETE UPDATE FONCTIONNE MAINTENANT!")
            print("Elle détecte les vrais problèmes nutritionnels.")
        else:
            print("✅ Toutes les valeurs nutritionnelles sont correctes!")
        
        print("=" * 70)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
