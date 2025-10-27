#!/usr/bin/env python3
"""
Test de toutes les requêtes SPARQL pour identifier celles qui ne fonctionnent pas
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_requete(nom, query):
    """Test une requête et retourne le nombre de résultats"""
    try:
        results = list(rdf_graph.query(query))
        return len(results), None
    except Exception as e:
        return 0, str(e)

def test_toutes_les_requetes():
    """Test toutes les requêtes SPARQL"""
    print("=== TEST DE TOUTES LES REQUETES SPARQL ===")
    
    # Requêtes à tester (simplifiées pour le test)
    requetes = {
        # ALIMENTS
        "ALIMENT UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?aliment ?nom ?caloriesActuelles ?nouvellesCaloriesSuggerees
            WHERE {
                ?aliment rdf:type ecobite:Aliment .
                ?aliment rdfs:label ?nom .
                ?aliment ecobite:calories ?caloriesActuelles .
                ?aliment ecobite:protéines ?proteines .
                ?aliment ecobite:glucides ?glucides .
                ?aliment ecobite:lipides ?lipides .
                BIND((?proteines * 4) + (?glucides * 4) + (?lipides * 9) AS ?nouvellesCaloriesSuggerees)
            }
        """,
        
        "ALIMENT DELETE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?aliment ?nom ?calories
            WHERE {
                ?aliment rdf:type ecobite:Aliment .
                ?aliment rdfs:label ?nom .
                ?aliment ecobite:calories ?calories .
                FILTER(?calories <= 0)
            }
        """,
        
        # REGIMES
        "REGIME READ": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?regime ?typeRegime ?individuNom
            WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?regime ecobite:suiviPar ?individu .
                ?individu rdfs:label ?individuNom .
            }
        """,
        
        "REGIME UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?regime ?individuNom ?typeRegimeActuel
            WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?regime ecobite:suiviPar ?individu .
                ?individu rdfs:label ?individuNom .
                BIND(STRAFTER(STR(?typeRegime), "#") AS ?typeRegimeActuel)
            }
        """,
        
        "REGIME DELETE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?regime ?individuNom ?typeRegime
            WHERE {
                ?regime rdf:type ?typeRegime .
                ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                ?regime ecobite:suiviPar ?individu .
                ?individu rdfs:label ?individuNom .
            }
        """,
        
        # RECOMMANDATIONS
        "RECO UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?recommandation ?individuNom ?statutActuel
            WHERE {
                ?recommandation rdf:type ecobite:RecommandationHybride .
                ?recommandation ecobite:recommandéPour ?individu .
                ?individu rdfs:label ?individuNom .
                OPTIONAL { ?recommandation ecobite:statut ?statutActuel . }
            }
        """,
        
        "RECO DELETE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?recommandation ?individuNom
            WHERE {
                ?recommandation rdf:type ecobite:RecommandationHybride .
                ?recommandation ecobite:recommandéPour ?individu .
                ?individu rdfs:label ?individuNom .
            }
        """,
        
        # EQUILIBRES
        "EQUILIBRE UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?equilibre ?individuNom ?imcActuel
            WHERE {
                ?equilibre rdf:type ecobite:ÉquilibreNutritif .
                ?equilibre ecobite:appartientÀ ?individu .
                ?individu rdfs:label ?individuNom .
                ?individu ecobite:poids ?poids .
                ?individu ecobite:taille ?taille .
                BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
            }
        """,
        
        # ACTIVITES
        "ACTIVITE UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?activite ?individuNom ?dureeActuelle
            WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:effectuéPar ?individu .
                ?individu rdfs:label ?individuNom .
                ?activite ecobite:duréeExercice ?dureeActuelle .
                ?activite ecobite:caloriesBrûlées ?caloriesActuelles .
                BIND(?dureeActuelle * 10 AS ?nouvelleCalories)
                FILTER(ABS(?nouvelleCalories - ?caloriesActuelles) > 50)
            }
        """,
        
        "ACTIVITE DELETE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?activite ?individuNom ?duree
            WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:effectuéPar ?individu .
                ?individu rdfs:label ?individuNom .
                ?activite ecobite:duréeExercice ?duree .
                FILTER(?duree <= 0 || ?duree > 300)
            }
        """,
        
        # TYPES EXERCICE
        "TYPE_EXERCICE UPDATE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?typeExercice ?nom ?utilisationsRecentes
            WHERE {
                ?typeExercice rdf:type ecobite:TypeExercice .
                ?typeExercice rdfs:label ?nom .
                {
                    SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsRecentes) WHERE {
                        ?activite rdf:type ecobite:ActiviteExercice .
                        ?activite ecobite:utilise ?typeExercice .
                    }
                    GROUP BY ?typeExercice
                }
                FILTER(?utilisationsRecentes < 5)
            }
        """,
        
        "TYPE_EXERCICE DELETE": """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?typeExercice ?nom ?utilisationsTotal
            WHERE {
                ?typeExercice rdf:type ecobite:TypeExercice .
                ?typeExercice rdfs:label ?nom .
                OPTIONAL {
                    SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsTotal) WHERE {
                        ?activite rdf:type ecobite:ActiviteExercice .
                        ?activite ecobite:utilise ?typeExercice .
                    }
                    GROUP BY ?typeExercice
                }
                BIND(IF(BOUND(?utilisationsTotal), ?utilisationsTotal, 0) AS ?utilisationsTotal)
                FILTER(?utilisationsTotal = 0)
            }
        """
    }
    
    # Tester chaque requête
    resultats = {}
    problematiques = []
    
    for nom, query in requetes.items():
        count, error = test_requete(nom, query)
        resultats[nom] = count
        
        if count == 0:
            problematiques.append((nom, error))
        
        status = "OK" if count > 0 else "PROBLEME"
        print(f"{status:8} | {nom:20} | {count:3} résultats")
    
    print(f"\n{'='*60}")
    print("RESUME")
    print(f"{'='*60}")
    print(f"Requêtes testées: {len(requetes)}")
    print(f"Requêtes OK: {len([r for r in resultats.values() if r > 0])}")
    print(f"Requêtes problématiques: {len(problematiques)}")
    
    if problematiques:
        print(f"\nREQUETES A CORRIGER:")
        for nom, error in problematiques:
            print(f"  - {nom}")
            if error:
                print(f"    Erreur: {error}")
    
    return problematiques

if __name__ == '__main__':
    print("=" * 60)
    print("TEST COMPLET DE TOUTES LES REQUETES SPARQL")
    print("=" * 60)
    
    try:
        problematiques = test_toutes_les_requetes()
        
        if not problematiques:
            print("\nTOUTES LES REQUETES FONCTIONNENT!")
        else:
            print(f"\n{len(problematiques)} REQUETES A CORRIGER IDENTIFIEES")
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
