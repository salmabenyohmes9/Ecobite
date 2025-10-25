from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from rdflib import Graph, URIRef, Literal, Namespace, RDF, RDFS, OWL
from rdflib.namespace import XSD
from rdflib.plugins.sparql import prepareUpdate
from ontologie.views import create_rdf_graph
from AlimentationNutrition.models import Aliment
from ActivityExercice.models import ActiviteExercice
from userprofil.models import Individu
from RecommandationScore.models import ScoreBienEtre
import os

def add_new_aliment_rdf(aliment_data):
    """
    Ajoute un nouvel aliment dans l'ontologie RDF
    Similaire à la fonction Java addNewHashtag()
    """
    try:
        # Charger le modèle RDF existant
        model = create_rdf_graph()

        # Namespace EcoBites
        NS = "http://example.org/ontologie_vie_durable#"

        # Créer la nouvelle URI pour l'aliment
        aliment_id = aliment_data.get('id', 0)
        new_aliment_uri = f"{NS}aliment#{aliment_id}"

        # Données de l'aliment
        nom = aliment_data.get('nom', '')
        categorie = aliment_data.get('categorie', '')
        calories = aliment_data.get('calories_aliment', 0)
        proteines = aliment_data.get('proteines', 0)
        glucides = aliment_data.get('glucides', 0)
        lipides = aliment_data.get('lipides', 0)

        # Ajouter directement les triples RDF (plus simple et fiable)
        aliment_uri = URIRef(new_aliment_uri)

        model.add((aliment_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#Aliment")))
        model.add((aliment_uri, RDFS.label, Literal(nom)))
        model.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#caloriesAliment"), Literal(calories, datatype=XSD.float)))
        model.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#protéines"), Literal(proteines, datatype=XSD.float)))
        model.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#glucides"), Literal(glucides, datatype=XSD.float)))
        model.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#lipides"), Literal(lipides, datatype=XSD.float)))
        model.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#categorie"), Literal(categorie)))

        # Sauvegarder le modèle mis à jour
        rdf_file_path = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
        model.serialize(destination=rdf_file_path, format='xml')

        return {
            'success': True,
            'message': f"Aliment '{nom}' ajouté avec succès dans le RDF!",
            'uri': new_aliment_uri,
            'triples': len(model)
        }

    except Exception as e:
        return {
            'success': False,
            'message': f"Erreur lors de l'ajout: {str(e)}",
            'error': str(e)
        }

def add_new_activity_rdf(activity_data):
    """
    Ajoute une nouvelle activité dans l'ontologie RDF
    """
    try:
        model = create_rdf_graph()
        NS = "http://example.org/ontologie_vie_durable#"

        activity_id = activity_data.get('id', 0)
        new_activity_uri = f"{NS}activite#{activity_id}"

        # Données de l'activité
        individu_nom = activity_data.get('individu_nom', '')
        duree = activity_data.get('duree_exercice', 0)
        calories = activity_data.get('calories_brulées', 0)
        intensite = activity_data.get('intensite_exercice', '')

        # Ajouter directement les triples RDF
        activity_uri = URIRef(new_activity_uri)
        individu_uri = URIRef(f"http://example.org/individu#{activity_data.get('individu_id', 0)}")

        model.add((activity_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#TypeExercice")))
        model.add((activity_uri, RDFS.label, Literal(f"Activité de {individu_nom}")))
        model.add((activity_uri, URIRef("http://example.org/ontologie_vie_durable#duréeExercice"), Literal(duree, datatype=XSD.integer)))
        model.add((activity_uri, URIRef("http://example.org/ontologie_vie_durable#caloriesBrûlées"), Literal(calories, datatype=XSD.float)))
        model.add((activity_uri, URIRef("http://example.org/ontologie_vie_durable#intensitéExercice"), Literal(intensite)))
        model.add((activity_uri, URIRef("http://example.org/ontologie_vie_durable#effectue"), individu_uri))

        # Sauvegarder
        rdf_file_path = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
        model.serialize(destination=rdf_file_path, format='xml')

        return {
            'success': True,
            'message': f"Activité ajoutée avec succès!",
            'uri': new_activity_uri
        }

    except Exception as e:
        return {
            'success': False,
            'message': f"Erreur: {str(e)}"
        }

def add_new_score_rdf(score_data):
    """
    Ajoute un nouveau score de bien-être dans l'ontologie RDF
    """
    try:
        model = create_rdf_graph()
        NS = "http://example.org/ontologie_vie_durable#"

        score_id = score_data.get('id', 0)
        new_score_uri = f"{NS}score#{score_id}"

        # Données du score
        individu_nom = score_data.get('individu_nom', '')
        score_physique = score_data.get('score_physique', 0)
        score_nutritionnel = score_data.get('score_nutritionnel', 0)

        # Ajouter directement les triples RDF
        score_uri = URIRef(new_score_uri)
        individu_uri = URIRef(f"http://example.org/individu#{score_data.get('individu_id', 0)}")

        model.add((score_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#ScoreBienÊtre")))
        model.add((score_uri, RDFS.label, Literal(f"Score de {individu_nom}")))
        model.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#scorePhysique"), Literal(score_physique, datatype=XSD.float)))
        model.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#scoreNutritionnel"), Literal(score_nutritionnel, datatype=XSD.float)))
        model.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#individu"), individu_uri))

        # Sauvegarder
        rdf_file_path = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
        model.serialize(destination=rdf_file_path, format='xml')

        return {
            'success': True,
            'message': f"Score ajouté avec succès!",
            'uri': new_score_uri
        }

    except Exception as e:
        return {
            'success': False,
            'message': f"Erreur: {str(e)}"
        }

def sync_django_to_rdf():
    """
    Synchronise toutes les données Django vers le RDF
    Version complète de la migration SQLite → RDF
    """
    try:
        model = create_rdf_graph()

        # Synchroniser les individus
        print("Synchronisation des individus...")
        for individu in Individu.objects.all():
            individu_uri = f"http://example.org/individu#{individu.id}"
            model.add((URIRef(individu_uri), RDF.type, URIRef("http://example.org/ontologie_vie_durable#Individu")))
            model.add((URIRef(individu_uri), RDFS.label, Literal(individu.nom)))
            model.add((URIRef(individu_uri), URIRef("http://example.org/ontologie_vie_durable#âge"), Literal(individu.age, datatype=XSD.integer)))
            model.add((URIRef(individu_uri), URIRef("http://example.org/ontologie_vie_durable#poids"), Literal(individu.poids, datatype=XSD.float)))
            model.add((URIRef(individu_uri), URIRef("http://example.org/ontologie_vie_durable#taille"), Literal(individu.taille, datatype=XSD.float)))
            model.add((URIRef(individu_uri), URIRef("http://example.org/ontologie_vie_durable#sexe"), Literal(individu.sexe, datatype=XSD.string)))

        # Synchroniser les aliments
        print("Synchronisation des aliments...")
        for aliment in Aliment.objects.all():
            aliment_uri = f"http://example.org/aliment#{aliment.id}"
            model.add((URIRef(aliment_uri), RDF.type, URIRef("http://example.org/ontologie_vie_durable#Aliment")))
            model.add((URIRef(aliment_uri), RDFS.label, Literal(aliment.nom)))
            model.add((URIRef(aliment_uri), URIRef("http://example.org/ontologie_vie_durable#caloriesAliment"), Literal(aliment.calories_aliment, datatype=XSD.float)))
            model.add((URIRef(aliment_uri), URIRef("http://example.org/ontologie_vie_durable#protéines"), Literal(aliment.proteines, datatype=XSD.float)))

        # Synchroniser les activités
        print("Synchronisation des activités...")
        for activite in ActiviteExercice.objects.select_related('individu').all():
            activite_uri = f"http://example.org/activite#{activite.id}"
            model.add((URIRef(activite_uri), RDF.type, URIRef("http://example.org/ontologie_vie_durable#TypeExercice")))
            model.add((URIRef(activite_uri), RDFS.label, Literal(f"Activité de {activite.individu.nom}")))
            model.add((URIRef(activite_uri), URIRef("http://example.org/ontologie_vie_durable#caloriesBrûlées"), Literal(activite.calories_brulées, datatype=XSD.float)))

        # Synchroniser les scores
        print("Synchronisation des scores...")
        for score in ScoreBienEtre.objects.select_related('individu').all():
            score_uri = f"http://example.org/score#{score.id}"
            model.add((URIRef(score_uri), RDF.type, URIRef("http://example.org/ontologie_vie_durable#ScoreBienÊtre")))
            model.add((URIRef(score_uri), RDFS.label, Literal(f"Score de {score.individu.nom}")))
            model.add((URIRef(score_uri), URIRef("http://example.org/ontologie_vie_durable#scorePhysique"), Literal(score.score_physique, datatype=XSD.float)))

        # Sauvegarder le RDF complet
        rdf_file_path = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
        model.serialize(destination=rdf_file_path, format='xml')

        return {
            'success': True,
            'message': "Synchronisation complète réussie!",
            'triples': len(model),
            'individus': Individu.objects.count(),
            'aliments': Aliment.objects.count(),
            'activites': ActiviteExercice.objects.count(),
            'scores': ScoreBienEtre.objects.count()
        }

    except Exception as e:
        return {
            'success': False,
            'message': f"Erreur de synchronisation: {str(e)}"
        }
