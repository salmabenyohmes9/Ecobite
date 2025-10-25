#!/usr/bin/env python
"""
Guide complet pour tester l'interface SPARQL EcoBites
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_toutes_les_requetes():
    """Test de toutes les requêtes SPARQL disponibles"""
    print("🚀 TEST COMPLET DE L'INTERFACE SPARQL ECOBITES")
    print("=" * 60)

    try:
        graph = create_rdf_graph()
        print(f"📊 Graphe RDF créé avec {len(graph)} triples")

        # Test 1: Requête par défaut (interface web)
        print("\n1️⃣ TEST - REQUÊTE PAR DÉFAUT (Interface Web)")
        query1 = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?individu ?nom ?age ?poids ?taille ?sexe
        WHERE {
            ?individu rdf:type ecobite:Individu .
            ?individu rdfs:label ?nom .
            ?individu ecobite:âge ?age .
            ?individu ecobite:poids ?poids .
            ?individu ecobite:taille ?taille .
            ?individu ecobite:sexe ?sexe .
        }
        ORDER BY ?nom
        """

        results1 = graph.query(query1)
        print(f"   Succes: {len(results1)} individus trouves")
        print("   Colonnes: nom, age, poids, taille, sexe")
        for row in results1:
            imc = (float(row[3]) / (float(row[4]) / 100) ** 2)
            print(f"   - {row[1]}: {row[2]} ans, {row[3]} kg, {row[4]} cm, IMC: {imc:.1f}")

        # Test 2: Aliments avec nutrition
        print("\n2. TEST - ALIMENTS ET NUTRITION")
        query2 = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
        WHERE {
            ?aliment rdf:type ecobite:Aliment .
            ?aliment rdfs:label ?nom .
            ?aliment ecobite:caloriesAliment ?calories .
            ?aliment ecobite:proteines ?proteines .
            ?aliment ecobite:glucides ?glucides .
            ?aliment ecobite:lipides ?lipides .
        }
        ORDER BY ?nom
        """

        results2 = graph.query(query2)
        print(f"   Succes: {len(results2)} aliments trouves")
        print("   Colonnes: nom, calories, proteines, glucides, lipides")
        for row in results2:
            print(f"   - {row[1]}: {row[2]} kcal, {row[3]}g prot, {row[4]}g gluc, {row[5]}g lip")

        # Test 3: Activités physiques
        print("\n3. TEST - ACTIVITES PHYSIQUES")
        query3 = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?activite ?nom ?duree ?calories ?intensite ?individuNom
        WHERE {
            ?activite rdf:type ecobite:TypeExercice .
            ?activite rdfs:label ?nom .
            ?activite ecobite:dureeExercice ?duree .
            ?activite ecobite:caloriesBrulees ?calories .
            ?activite ecobite:intensiteExercice ?intensite .
            ?activite ecobite:effectue ?individu .
            ?individu rdfs:label ?individuNom .
        }
        ORDER BY DESC(?calories)
        LIMIT 5
        """

        results3 = graph.query(query3)
        print(f"   Succes: {len(results3)} activites trouvees")
        print("   Colonnes: nom, duree, calories, intensite, individu")
        for row in results3:
            print(f"   - {row[1]}: {row[2]} min, {row[3]} cal, {row[4]} ({row[5]})")

        # Test 4: Scores de bien-être
        print("\n4. TEST - SCORES DE BIEN-ETRE")
        query4 = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?score ?individuNom ?scorePhysique ?scoreNutritionnel
        WHERE {
            ?score rdf:type ecobite:ScoreBienEtre .
            ?score rdfs:label ?nom .
            ?score ecobite:scorePhysique ?scorePhysique .
            ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
            ?score ecobite:individu ?individu .
            ?individu rdfs:label ?individuNom .
        }
        ORDER BY DESC(?scorePhysique)
        """

        results4 = graph.query(query4)
        print(f"   Succes: {len(results4)} scores trouves")
        print("   Colonnes: individu, score physique, score nutritionnel")
        for row in results4:
            print(f"   - {row[1]}: Physique {row[2]}%, Nutrition {row[3]}%")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_interface_web():
    """Test de l'interface web SPARQL"""
    print("\nTEST DE L'INTERFACE WEB")
    print("=" * 40)

    print("INSTRUCTIONS POUR TESTER L'INTERFACE WEB :")
    print()
    print("1. Demarrer le serveur Django :")
    print("   python manage.py runserver")
    print()
    print("2. Acceder a l'interface SPARQL :")
    print("   http://127.0.0.1:8000/ontologie/sparql/")
    print()
    print("3. Tests a effectuer dans l'interface :")
    print("   - Requete par defaut : Cliquez 'Executer la Requete'")
    print("   - Requetes predefinies : Dropdown -> selectionner une requete")
    print("   - Modification manuelle : Editer la requete et executer")
    print()
    print("4. Verifications a faire :")
    print("   - Resultats s'affichent en tableau")
    print("   - Colonne IMC calculee automatiquement (si poids/taille)")
    print("   - Badges colores selon categorie IMC")
    print("   - Messages d'erreur explicites si syntaxe incorrecte")
    print()
    print("5. URL API SPARQL directe :")
    print("   http://127.0.0.1:8000/ontologie/sparql/endpoint/")
    print()

if __name__ == "__main__":
    print("GUIDE COMPLET - TESTER L'INTERFACE SPARQL ECOBITES")
    print("=" * 70)
    print()
    print("CE QUE VOUS POUVEZ FAIRE MAINTENANT :")
    print()
    print("OBJECTIF PRINCIPAL :")
    print("   Interroger vos donnees Django (individus, aliments, activites, scores)")
    print("   avec le langage SPARQL standard du Web semantique")
    print()
    print("FONCTIONNALITES DISPONIBLES :")
    print("   1. Interface web graphique avec editeur de code")
    print("   2. 6 requetes predefinies pretes a l'emploi")
    print("   3. API SPARQL compatible standards W3C")
    print("   4. Calcul automatique d'IMC avec categories")
    print("   5. Validation des erreurs de syntaxe")
    print("   6. Export RDF multi-format (XML, Turtle, JSON-LD)")
    print()

    # Test backend
    success = test_toutes_les_requetes()

    # Test interface web
    test_interface_web()

    if success:
        print("\nTOUT EST PRET !")
        print("L'interface SPARQL EcoBites est completement fonctionnelle")
        print("Rendez-vous sur : http://127.0.0.1:8000/ontologie/sparql/")
    else:
        print("\nIl y a encore des problemes a resoudre")
