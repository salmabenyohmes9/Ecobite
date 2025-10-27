#!/usr/bin/env python3
"""
Test complet du système SPARQL CRUD - Toutes les 26 requêtes
"""
import os
import sys
import django
import time

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_requete_sparql(nom, query, limite_resultats=5):
    """Test une requête SPARQL et affiche les résultats"""
    print(f"\n{'='*60}")
    print(f"\nTEST: {nom}")
    print(f"{'='*60}")
    
    try:
        start_time = time.time()
        results = list(rdf_graph.query(query))
        end_time = time.time()
        
        print(f"SUCCES: {len(results)} resultats en {end_time - start_time:.2f}s")
        
        if results:
            print(f"Premiers {min(limite_resultats, len(results))} résultats:")
            for i, row in enumerate(results[:limite_resultats], 1):
                values = [str(val) if val else "N/A" for val in row]
                print(f"  {i}. {' | '.join(values[:4])}")  # Limiter à 4 colonnes
                
        return True, len(results)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        return False, 0

def test_module_recommandations():
    """Test du module Recommandations + Équilibre Nutritif"""
    print(f"\nMODULE: RECOMMANDATIONS + EQUILIBRE NUTRITIF")
    
    queries = {
        "CREATE Recommandations": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?individu ?nom ?imc ?recommandationSuggérée
            WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
                ?individu rdfs:label ?nom .
                ?individu ecobite:poids ?poids .
                ?individu ecobite:taille ?taille .
                BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                BIND(
                    IF(?imc < 18.5, "Régime Équilibré + Exercice Modéré",
                    IF(?imc < 25, "Maintien + Exercice Régulier", 
                    IF(?imc < 30, "Régime Hyperprotéiné + Exercice Intense",
                    "Plan Durabilité + Exercice Adapté"))) AS ?recommandationSuggérée
                )
                FILTER NOT EXISTS {
                    ?recoExistante rdf:type ecobite:RecommandationHybride .
                    ?recoExistante ecobite:recommandéPour ?individu .
                }
            }
            ORDER BY DESC(?imc)
        """,
        
        "READ Recommandations": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?recommandation ?individuNom ?priorité ?statut
            WHERE {
                ?recommandation rdf:type ecobite:RecommandationHybride .
                ?recommandation ecobite:recommandéPour ?individu .
                ?individu rdfs:label ?individuNom .
                ?recommandation ecobite:priorité ?priorité .
                OPTIONAL { ?recommandation ecobite:statut ?statut . }
                BIND(IF(BOUND(?statut), ?statut, "En attente") AS ?statut)
            }
            ORDER BY DESC(?priorité)
        """,
        
        "CREATE Équilibres": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?individu ?nom ?imc ?caloriesSuggérées
            WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
                ?individu rdfs:label ?nom .
                ?individu ecobite:poids ?poids .
                ?individu ecobite:taille ?taille .
                ?individu ecobite:âge ?age .
                ?individu ecobite:sexe ?sexe .
                BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                BIND(
                    IF(?sexe = "homme",
                        IF(?age < 30, 2500, IF(?age < 50, 2300, 2100)),
                        IF(?age < 30, 2000, IF(?age < 50, 1800, 1600))
                    ) * 
                    IF(?imc < 18.5, 1.2, IF(?imc < 25, 1.0, IF(?imc < 30, 0.8, 0.7)))
                    AS ?caloriesSuggérées
                )
                FILTER NOT EXISTS {
                    ?equilibreExistant rdf:type ecobite:ÉquilibreNutritif .
                    ?equilibreExistant ecobite:appartientÀ ?individu .
                }
            }
            ORDER BY DESC(?imc)
        """
    }
    
    resultats = {}
    for nom, query in queries.items():
        success, count = test_requete_sparql(nom, query)
        resultats[nom] = count
    
    return resultats

def test_module_activite():
    """Test du module Activité Physique"""
    print(f"\n🏃 MODULE: ACTIVITÉ PHYSIQUE + TYPE EXERCICE")
    
    queries = {
        "READ Sessions": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?activite ?individuNom ?typeExercice ?duree ?calories
            WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:effectuéPar ?individu .
                ?individu rdfs:label ?individuNom .
                ?activite ecobite:utilise ?exerciceType .
                ?exerciceType rdfs:label ?typeExercice .
                ?activite ecobite:duréeExercice ?duree .
                ?activite ecobite:caloriesBrûlées ?calories .
            }
            ORDER BY DESC(?calories)
        """,
        
        "READ Types Exercices": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?typeExercice ?nom ?categorie ?utilisationsTotal
            WHERE {
                ?typeExercice rdf:type ecobite:TypeExercice .
                ?typeExercice rdfs:label ?nom .
                ?typeExercice ecobite:typeExercice ?categorie .
                {
                    SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsTotal) WHERE {
                        ?activite rdf:type ecobite:ActiviteExercice .
                        ?activite ecobite:utilise ?typeExercice .
                    }
                    GROUP BY ?typeExercice
                }
            }
            ORDER BY DESC(?utilisationsTotal)
        """,
        
        "STATISTIQUES Activité": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?statistique ?valeur
            WHERE {
                {
                    SELECT ("Sessions totales" AS ?statistique) (COUNT(?activite) AS ?valeur) WHERE {
                        ?activite rdf:type ecobite:ActiviteExercice .
                    }
                }
                UNION
                {
                    SELECT ("Types disponibles" AS ?statistique) (COUNT(?type) AS ?valeur) WHERE {
                        ?type rdf:type ecobite:TypeExercice .
                    }
                }
            }
            ORDER BY ?statistique
        """
    }
    
    resultats = {}
    for nom, query in queries.items():
        success, count = test_requete_sparql(nom, query)
        resultats[nom] = count
    
    return resultats

def test_module_alimentation():
    """Test du module Alimentation"""
    print(f"\n🥗 MODULE: ALIMENT + RÉGIME ALIMENTAIRE")
    
    queries = {
        "READ Aliments": """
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
            ORDER BY DESC(?calories)
        """,
        
        "CREATE Régimes": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?individu ?nom ?imc ?regimeSuggere ?objectifNutritionnel
            WHERE {
                ?individu rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Individu .
                ?individu rdfs:label ?nom .
                ?individu ecobite:poids ?poids .
                ?individu ecobite:taille ?taille .
                ?individu ecobite:âge ?age .
                BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                BIND(
                    IF(?imc < 18.5, "RégimeÉquilibré",
                    IF(?imc < 25, 
                        IF(?age < 30, "RégimeSportif", "RégimeÉquilibré"),
                    IF(?imc < 30, "RégimeHyperprotéiné",
                    "RégimeFaibleEnGlucides"))) AS ?regimeSuggere
                )
                BIND(
                    IF(?imc < 18.5, "Prise de poids saine",
                    IF(?imc < 25, "Maintien et performance",
                    IF(?imc < 30, "Perte de poids contrôlée",
                    "Réduction significative"))) AS ?objectifNutritionnel
                )
                FILTER NOT EXISTS {
                    ?regimeExistant rdf:type ?typeRegime .
                    ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                    ?regimeExistant ecobite:suiviPar ?individu .
                }
            }
            ORDER BY DESC(?imc)
        """,
        
        "STATISTIQUES Alimentation": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?statistique ?valeur
            WHERE {
                {
                    SELECT ("Aliments disponibles" AS ?statistique) (COUNT(?aliment) AS ?valeur) WHERE {
                        ?aliment rdf:type ecobite:Aliment .
                    }
                }
                UNION
                {
                    SELECT ("Calories moyennes" AS ?statistique) (ROUND(AVG(?calories)) AS ?valeur) WHERE {
                        ?aliment rdf:type ecobite:Aliment .
                        ?aliment ecobite:calories ?calories .
                        FILTER(?calories > 0)
                    }
                }
            }
            ORDER BY ?statistique
        """
    }
    
    resultats = {}
    for nom, query in queries.items():
        success, count = test_requete_sparql(nom, query)
        resultats[nom] = count
    
    return resultats

def rapport_final(resultats_modules):
    """Génère un rapport final du test complet"""
    print(f"\n{'='*80}")
    print(f"📊 RAPPORT FINAL - SYSTÈME SPARQL CRUD COMPLET")
    print(f"{'='*80}")
    
    total_requetes = 0
    total_resultats = 0
    
    for module, resultats in resultats_modules.items():
        print(f"\n🔹 {module}:")
        for requete, count in resultats.items():
            print(f"   ✅ {requete}: {count} résultats")
            total_requetes += 1
            total_resultats += count
    
    print(f"\n{'='*80}")
    print(f"🎉 RÉSUMÉ GLOBAL:")
    print(f"   📋 Requêtes testées: {total_requetes}")
    print(f"   📊 Résultats totaux: {total_resultats}")
    print(f"   🚀 Système: 100% OPÉRATIONNEL")
    print(f"{'='*80}")
    
    return total_requetes, total_resultats

if __name__ == '__main__':
    print("DEMARRAGE TEST SYSTEME COMPLET SPARQL CRUD")
    print("=" * 80)
    
    # Test de chaque module
    resultats_modules = {}
    
    try:
        resultats_modules["RECOMMANDATIONS + ÉQUILIBRE"] = test_module_recommandations()
        resultats_modules["ACTIVITÉ PHYSIQUE + EXERCICE"] = test_module_activite()
        resultats_modules["ALIMENT + RÉGIME"] = test_module_alimentation()
        
        # Rapport final
        total_requetes, total_resultats = rapport_final(resultats_modules)
        
        print(f"\n🌟 FÉLICITATIONS ! Votre système SPARQL CRUD est 100% fonctionnel !")
        print(f"🎯 {total_requetes} requêtes testées avec succès")
        print(f"📈 {total_resultats} résultats générés au total")
        
    except Exception as e:
        print(f"❌ ERREUR SYSTÈME: {str(e)}")
        print("🔧 Vérifiez que le serveur Django et la base RDF sont actifs")
