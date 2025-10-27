#!/usr/bin/env python3
"""
Test des requêtes CRUD pour Activité Physique et Types d'Exercices
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph

def test_crud_activite_create():
    """Test CREATE - Nouvelle Session d'Exercice"""
    print("=== CREATE - Nouvelle Session d'Exercice ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?typeExercice ?dureeRecommandee ?intensiteRecommandee ?caloriesEstimees
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:âge ?age .
        
        # Types d'exercices disponibles
        ?exerciceType rdf:type ecobite:TypeExercice .
        ?exerciceType rdfs:label ?typeExercice .
        ?exerciceType ecobite:typeExercice ?categorie .
        
        # Recommandations basées sur profil
        BIND(
            IF(?age < 30, 45,
            IF(?age < 50, 35, 25)) AS ?dureeRecommandee
        )
        
        BIND(
            IF(?categorie = "cardio", "moderee",
            IF(?categorie = "musculation", "intense", "faible")) AS ?intensiteRecommandee
        )
        
        # Estimation calories (poids × durée × facteur)
        BIND(?poids * ?dureeRecommandee * 0.1 AS ?caloriesEstimees)
    }
    ORDER BY ?nom ?typeExercice
    """
    
    results = list(rdf_graph.query(query))
    print(f"Recommandations pour nouvelles sessions: {len(results)}")
    
    for i, row in enumerate(results[:10]):  # Limiter à 10 résultats
        nom = row[1] if row[1] else "N/A"
        typeExercice = row[2] if row[2] else "N/A"
        duree = f"{float(row[3]):.0f}" if row[3] else "N/A"
        intensite = row[4] if row[4] else "N/A"
        calories = f"{float(row[5]):.0f}" if row[5] else "N/A"
        
        print(f"  {i+1}. {nom} - {typeExercice}")
        print(f"     Duree: {duree}min, Intensite: {intensite}, Calories: {calories}")

def test_crud_activite_read():
    """Test READ - Sessions d'Exercice par Utilisateur"""
    print("\n=== READ - Sessions d'Exercice par Utilisateur ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?activite ?individuNom ?typeExercice ?duree ?intensite ?calories ?date
    WHERE {
        ?activite rdf:type ecobite:ActiviteExercice .
        ?activite ecobite:effectuéPar ?individu .
        ?individu rdfs:label ?individuNom .
        ?activite ecobite:utilise ?exerciceType .
        ?exerciceType rdfs:label ?typeExercice .
        ?activite ecobite:duréeExercice ?duree .
        ?activite ecobite:intensitéExercice ?intensite .
        ?activite ecobite:caloriesBrûlées ?calories .
        OPTIONAL { ?activite ecobite:dateExercice ?date . }
    }
    ORDER BY DESC(?date) ?individuNom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Sessions d'exercice existantes: {len(results)}")
    
    for i, row in enumerate(results[:15]):  # Limiter à 15 résultats
        individuNom = row[1] if row[1] else "N/A"
        typeExercice = row[2] if row[2] else "N/A"
        duree = f"{float(row[3]):.0f}" if row[3] else "N/A"
        intensite = row[4] if row[4] else "N/A"
        calories = f"{float(row[5]):.0f}" if row[5] else "N/A"
        date = row[6] if row[6] else "N/A"
        
        print(f"  {i+1}. {individuNom}: {typeExercice} - {duree}min")
        print(f"     Intensite: {intensite}, Calories: {calories}, Date: {date}")

def test_crud_type_exercice_read():
    """Test READ - Catalogue Complet des Types d'Exercices"""
    print("\n=== READ - Catalogue Complet des Types d'Exercices ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?typeExercice ?nom ?categorie ?description ?utilisationsTotal ?popularite
    WHERE {
        ?typeExercice rdf:type ecobite:TypeExercice .
        ?typeExercice rdfs:label ?nom .
        ?typeExercice ecobite:typeExercice ?categorie .
        OPTIONAL { ?typeExercice rdfs:comment ?description . }
        
        # Compter les utilisations
        {
            SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsTotal) WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:utilise ?typeExercice .
            }
            GROUP BY ?typeExercice
        }
        
        # Calculer popularité
        BIND(
            IF(?utilisationsTotal >= 50, "Très populaire",
            IF(?utilisationsTotal >= 20, "Populaire",
            IF(?utilisationsTotal >= 5, "Modéré", "Peu utilisé"))) AS ?popularite
        )
    }
    ORDER BY DESC(?utilisationsTotal) ?categorie ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Types d'exercices dans le catalogue: {len(results)}")
    
    for row in results:
        nom = row[1] if row[1] else "N/A"
        categorie = row[2] if row[2] else "N/A"
        description = row[3] if row[3] else "N/A"
        utilisations = f"{int(row[4])}" if row[4] else "0"
        popularite = row[5] if row[5] else "N/A"
        
        print(f"  TYPE: {nom} ({categorie})")
        print(f"     Utilisations: {utilisations}, Popularite: {popularite}")
        if description != "N/A":
            print(f"     Description: {description}")

def test_activite_statistiques():
    """Test STATISTIQUES - Activité Physique Complètes"""
    print("\n=== STATISTIQUES - Activité Physique Complètes ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?statistique ?valeur ?details
    WHERE {
        {
            # Total des sessions d'exercice
            SELECT ("Sessions totales" AS ?statistique) (COUNT(?activite) AS ?valeur) ("Toutes activités confondues" AS ?details) WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
            }
        }
        UNION
        {
            # Types d'exercices disponibles
            SELECT ("Types disponibles" AS ?statistique) (COUNT(?type) AS ?valeur) ("Catalogue complet" AS ?details) WHERE {
                ?type rdf:type ecobite:TypeExercice .
            }
        }
        UNION
        {
            # Utilisateurs actifs
            SELECT ("Utilisateurs actifs" AS ?statistique) (COUNT(DISTINCT ?individu) AS ?valeur) ("Avec au moins une activité" AS ?details) WHERE {
                ?activite rdf:type ecobite:ActiviteExercice .
                ?activite ecobite:effectuéPar ?individu .
            }
        }
    }
    ORDER BY ?statistique
    """
    
    results = list(rdf_graph.query(query))
    print(f"Statistiques du module activité physique:")
    
    for row in results:
        statistique = row[0] if row[0] else "N/A"
        valeur = f"{int(row[1])}" if row[1] else "0"
        details = row[2] if row[2] else "N/A"
        
        print(f"  STAT: {statistique} = {valeur}")
        print(f"     Details: {details}")

def test_crud_type_exercice_create():
    """Test CREATE - Nouveau Type d'Exercice"""
    print("\n=== CREATE - Nouveau Type d'Exercice ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?categorieManquante ?utilisateursInteresses ?prioriteCreation
    WHERE {
        # Analyser les préférences utilisateurs
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:âge ?age .
        
        # Identifier les catégories manquantes selon profil
        BIND(
            IF(?age < 25, "fitness_moderne",
            IF(?age < 40, "crossfit",
            IF(?age < 60, "aquagym", "tai_chi"))) AS ?categorieManquante
        )
        
        # Vérifier si le type existe déjà
        FILTER NOT EXISTS {
            ?existant rdf:type ecobite:TypeExercice .
            ?existant ecobite:typeExercice ?categorieManquante .
        }
    }
    GROUP BY ?categorieManquante
    ORDER BY ?categorieManquante
    """
    
    results = list(rdf_graph.query(query))
    print(f"Nouveaux types d'exercices suggérés: {len(results)}")
    
    for row in results:
        categorie = row[0] if row[0] else "N/A"
        print(f"  SUGGESTION: {categorie}")
        print(f"     Raison: Demandé par profils utilisateurs selon âge")

if __name__ == '__main__':
    test_crud_activite_create()
    test_crud_activite_read()
    test_crud_type_exercice_read()
    test_activite_statistiques()
    test_crud_type_exercice_create()
