from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from .models import RDFClass, RDFProperty, RDFIndividual, RDFTriple, OntologieMapping
from userprofil.models import Individu
from ActivityExercice.models import ActiviteExercice
from AlimentationNutrition.models import Aliment, RegimeAlimentaire
from RecommandationScore.models import RecommandationHybride, ScoreBienEtre
from rdflib import Graph, URIRef, Literal, Namespace, RDF, RDFS, OWL
from rdflib.namespace import XSD
from rdflib.plugins.sparql import prepareUpdate
import json

@login_required
def index(request):
    """Vue principale de l'ontologie"""
    context = {
        'classes_count': RDFClass.objects.count(),
        'properties_count': RDFProperty.objects.count(),
        'individuals_count': RDFIndividual.objects.count(),
        'triples_count': RDFTriple.objects.count(),
    }
    return render(request, 'ontologie/index.html', context)

@login_required
def rdf_export(request):
    """Export des données en RDF/XML"""
    rdf_content = generate_rdf_xml()
    return HttpResponse(rdf_content, content_type='application/rdf+xml')

@login_required
def rdf_turtle_export(request):
    """Export des données en Turtle"""
    turtle_content = generate_turtle()
    return HttpResponse(turtle_content, content_type='text/turtle')

@login_required
def rdf_jsonld_export(request):
    """Export des données en JSON-LD"""
    jsonld_content = generate_jsonld()
    return JsonResponse(jsonld_content)

@login_required
@login_required
@login_required
def mapping_view(request):
    """Vue pour gérer le mapping ontologique"""
    mappings = OntologieMapping.objects.all()
    return render(request, 'ontologie/mapping.html', {'mappings': mappings})

@login_required
@login_required
@login_required
def semantic_validation(request):
    """Validation sémantique des données"""
    errors = validate_semantic_constraints()
    return render(request, 'ontologie/validation.html', {'errors': errors})

@login_required
@login_required
def api_classes(request):
    """API pour les classes RDF"""
    classes = RDFClass.objects.all()
    data = [{
        'uri': cls.uri,
        'label': cls.label,
        'comment': cls.comment,
        'parent_class': cls.parent_class.label if cls.parent_class else None,
    } for cls in classes]
    return JsonResponse(data, safe=False)

@login_required
@login_required
def api_properties(request):
    """API pour les propriétés RDF"""
    properties = RDFProperty.objects.all()
    data = [{
        'uri': prop.uri,
        'label': prop.label,
        'comment': prop.comment,
        'property_type': prop.property_type,
        'domain': [d.label for d in prop.domain.all()],
        'range': [r.label for r in prop.range.all()],
    } for prop in properties]
    return JsonResponse(data, safe=False)

@login_required
@login_required
def api_individuals(request):
    """API pour les individus RDF"""
    individuals = RDFIndividual.objects.all()
    data = [{
        'uri': ind.uri,
        'label': ind.label,
        'comment': ind.comment,
        'rdf_class': ind.rdf_class.label,
        'related_object_type': ind.related_object_type,
        'related_object_id': ind.related_object_id,
    } for ind in individuals]
    return JsonResponse(data, safe=False)

def generate_rdf_xml():
    """Génère le contenu RDF/XML"""
    # En-tête RDF
    rdf = ['<?xml version="1.0" encoding="UTF-8"?>']
    rdf.append('<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"')
    rdf.append('         xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"')
    rdf.append('         xmlns:owl="http://www.w3.org/2002/07/owl#"')
    rdf.append('         xmlns:ecobite="http://example.org/ontologie_vie_durable#">')

    # Ajouter l'ontologie
    rdf.append('  <owl:Ontology rdf:about="http://example.org/ontologie_vie_durable">')
    rdf.append('    <rdfs:comment>Ontologie modélisant les liens entre l\'alimentation, les habitudes de vie, l\'activité physique et la durabilité environnementale</rdfs:comment>')
    rdf.append('    <rdfs:label>Ontologie Vie Durable</rdfs:label>')
    rdf.append('  </owl:Ontology>')

    # Ajouter les classes
    for rdf_class in RDFClass.objects.all():
        rdf.append(f'  <owl:Class rdf:about="{rdf_class.uri}">')
        rdf.append(f'    <rdfs:label>{rdf_class.label}</rdfs:label>')
        if rdf_class.comment:
            rdf.append(f'    <rdfs:comment>{rdf_class.comment}</rdfs:comment>')
        if rdf_class.parent_class:
            rdf.append(f'    <rdfs:subClassOf rdf:resource="{rdf_class.parent_class.uri}"/>')
        rdf.append('  </owl:Class>')

    # Ajouter les propriétés
    for prop in RDFProperty.objects.all():
        if prop.property_type == 'ObjectProperty':
            rdf.append(f'  <owl:ObjectProperty rdf:about="{prop.uri}">')
        else:
            rdf.append(f'  <owl:DatatypeProperty rdf:about="{prop.uri}">')

        rdf.append(f'    <rdfs:label>{prop.label}</rdfs:label>')
        if prop.comment:
            rdf.append(f'    <rdfs:comment>{prop.comment}</rdfs:comment>')

        for domain in prop.domain.all():
            rdf.append(f'    <rdfs:domain rdf:resource="{domain.uri}"/>')
        for range_cls in prop.range.all():
            rdf.append(f'    <rdfs:range rdf:resource="{range_cls.uri}"/>')

        rdf.append('  </owl:ObjectProperty>' if prop.property_type == 'ObjectProperty' else '  </owl:DatatypeProperty>')

    # Ajouter les individus et leurs triples
    for individual in RDFIndividual.objects.all():
        rdf.append(f'  <{individual.rdf_class.label.split()[-1]} rdf:about="{individual.uri}">')
        rdf.append(f'    <rdfs:label>{individual.label}</rdfs:label>')
        if individual.comment:
            rdf.append(f'    <rdfs:comment>{individual.comment}</rdfs:comment>')

        # Ajouter les triples
        for triple in individual.triples_as_subject.all():
            if triple.predicate.property_type == 'ObjectProperty':
                rdf.append(f'    <{triple.predicate.label.replace(" ", "_")} rdf:resource="{triple.object}"/>')
            else:
                rdf.append(f'    <{triple.predicate.label.replace(" ", "_")} rdf:datatype="http://www.w3.org/2001/XMLSchema#{get_xsd_type(triple.object)}">{triple.object}</{triple.predicate.label.replace(" ", "_")}>')

        rdf.append(f'  </{individual.rdf_class.label.split()[-1]}>')

    rdf.append('</rdf:RDF>')
    return '\n'.join(rdf)

def generate_turtle():
    """Génère le contenu Turtle"""
    turtle = []

    # En-tête
    turtle.append('@prefix : <http://example.org/ontologie_vie_durable#> .')
    turtle.append('@prefix owl: <http://www.w3.org/2002/07/owl#> .')
    turtle.append('@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .')
    turtle.append('@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .')
    turtle.append('@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .')
    turtle.append('')

    # Ontologie
    turtle.append(':ontologie_vie_durable a owl:Ontology ;')
    turtle.append('    rdfs:comment "Ontologie modélisant les liens entre l\'alimentation, les habitudes de vie, l\'activité physique et la durabilité environnementale" ;')
    turtle.append('    rdfs:label "Ontologie Vie Durable" .')
    turtle.append('')

    # Classes
    for rdf_class in RDFClass.objects.all():
        turtle.append(f':{rdf_class.label.replace(" ", "_")} a owl:Class ;')
        turtle.append(f'    rdfs:label "{rdf_class.label}" ;')
        if rdf_class.comment:
            turtle.append(f'    rdfs:comment "{rdf_class.comment}" ;')
        if rdf_class.parent_class:
            turtle.append(f'    rdfs:subClassOf :{rdf_class.parent_class.label.replace(" ", "_")} ;')
        turtle.append('    .')
        turtle.append('')

    # Propriétés
    for prop in RDFProperty.objects.all():
        if prop.property_type == 'ObjectProperty':
            turtle.append(f':{prop.label.replace(" ", "_")} a owl:ObjectProperty ;')
        else:
            turtle.append(f':{prop.label.replace(" ", "_")} a owl:DatatypeProperty ;')

        turtle.append(f'    rdfs:label "{prop.label}" ;')
        if prop.comment:
            turtle.append(f'    rdfs:comment "{prop.comment}" ;')

        for domain in prop.domain.all():
            turtle.append(f'    rdfs:domain :{domain.label.replace(" ", "_")} ;')
        for range_cls in prop.range.all():
            turtle.append(f'    rdfs:range :{range_cls.label.replace(" ", "_")} ;')

        turtle.append('    .')
        turtle.append('')

    return '\n'.join(turtle)

def generate_jsonld():
    """Génère le contenu JSON-LD"""
    context = {
        "@context": {
            "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
            "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
            "owl": "http://www.w3.org/2002/07/owl#",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
            "label": "rdfs:label",
            "comment": "rdfs:comment"
        },
        "@type": "owl:Ontology",
        "@id": "http://example.org/ontologie_vie_durable",
        "label": "Ontologie Vie Durable",
        "comment": "Ontologie modélisant les liens entre l'alimentation, les habitudes de vie, l'activité physique et la durabilité environnementale"
    }

    return context

def validate_semantic_constraints():
    """Valide les contraintes sémantiques"""
    errors = []

    # Vérifier que chaque individu a au moins une recommandation
    individus_sans_recommandation = Individu.objects.filter(recommandationhybride__isnull=True)
    if individus_sans_recommandation.exists():
        errors.append({
            'type': 'missing_recommendation',
            'message': f'{individus_sans_recommandation.count()} individus sans recommandation',
            'individuals': [ind.nom for ind in individus_sans_recommandation]
        })

    # Vérifier que chaque aliment a une empreinte carbone
    from durabiliteImparctEnvironnement.models import EmpreinteCarbone
    aliments_sans_empreinte = Aliment.objects.filter(empreintecarbone__isnull=True)
    if aliments_sans_empreinte.exists():
        errors.append({
            'type': 'missing_carbon_footprint',
            'message': f'{aliments_sans_empreinte.count()} aliments sans empreinte carbone',
            'aliments': [alim.nom for alim in aliments_sans_empreinte]
        })

    return errors

def get_xsd_type(value):
    """Détermine le type XSD d'une valeur"""
    try:
        int(value)
        return 'integer'
    except ValueError:
        try:
            float(value)
            return 'float'
        except ValueError:
            return 'string'

@login_required
def sparql_interface(request):
    """Interface web pour les requêtes SPARQL"""
    return render(request, 'ontologie/sparql.html')

@login_required
def sparql_query(request):
    """Endpoint pour exécuter des requêtes SPARQL"""
    if request.method == 'POST':
        query = request.POST.get('sparql_query', '')
        query_format = request.POST.get('format', 'json')

        try:
            # Créer le graphe RDF à partir des données Django
            graph = create_rdf_graph()

            # Exécuter la requête SPARQL
            results = graph.query(query)

            if query_format == 'json':
                # Convertir les résultats en JSON
                results_data = []
                for row in results:
                    result_dict = {}
                    for i, var in enumerate(results.vars):
                        value = row[i]
                        if isinstance(value, URIRef):
                            result_dict[str(var)] = str(value)
                        else:
                            result_dict[str(var)] = str(value)
                    results_data.append(result_dict)
                return JsonResponse({'results': results_data, 'variables': [str(v) for v in results.vars]})
            else:
                # Format XML par défaut - sérialiser le graphe complet
                xml_output = graph.serialize(format='xml')
                return HttpResponse(xml_output, content_type='application/rdf+xml')

        except Exception as e:
            # Log détaillé de l'erreur
            import traceback
            print(f"Erreur SPARQL: {str(e)}")
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({'error': str(e), 'traceback': traceback.format_exc()}, status=400)

    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

@login_required
def sparql_endpoint(request):
    """Endpoint SPARQL compatible avec les standards"""
    if request.method == 'GET':
        query = request.GET.get('query', '')
        format_param = request.GET.get('format', 'json')
    elif request.method == 'POST':
        query = request.POST.get('query', '')
        format_param = request.POST.get('format', 'json')
    else:
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    try:
        graph = create_rdf_graph()
        results = graph.query(query)

        if format_param == 'json':
            # Format JSON standard SPARQL
            results_data = {
                'head': {'vars': [str(v) for v in results.vars]},
                'results': {'bindings': []}
            }
            for row in results:
                binding = {}
                for i, var in enumerate(results.vars):
                    value = row[i]
                    binding[str(var)] = {
                        'type': 'uri' if isinstance(value, URIRef) else 'literal',
                        'value': str(value)
                    }
                results_data['results']['bindings'].append(binding)
            return JsonResponse(results_data)
        else:
            return JsonResponse({'error': 'Format non supporté'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def sparql_results(request):
    """Vue pour afficher les résultats SPARQL de manière élégante"""
    query = request.GET.get('query', '')
    variables = request.GET.getlist('variables')
    results_data = request.GET.getlist('results')

    # Parser les résultats depuis les paramètres GET
    results = []
    if results_data:
        import ast
        try:
            results = ast.literal_eval(results_data[0])
        except:
            results = []

    context = {
        'query': query,
        'variables': variables,
        'results': results,
        'execution_time': request.GET.get('execution_time', '< 1s'),
    }

    return render(request, 'ontologie/sparql_results.html', context)

@login_required
@login_required
@login_required
def mapping_view(request):
    """Vue pour gérer le mapping ontologique"""
    mappings = OntologieMapping.objects.all()
    return render(request, 'ontologie/mapping.html', {'mappings': mappings})

@login_required
@login_required
@login_required
def semantic_validation(request):
    """Validation sémantique des données"""
    errors = validate_semantic_constraints()
    return render(request, 'ontologie/validation.html', {'errors': errors})

@login_required
@login_required
def api_classes(request):
    """API pour les classes RDF"""
    classes = RDFClass.objects.all()
    data = [{
        'uri': cls.uri,
        'label': cls.label,
        'comment': cls.comment,
        'parent_class': cls.parent_class.label if cls.parent_class else None,
    } for cls in classes]
    return JsonResponse(data, safe=False)

@login_required
@login_required
def api_properties(request):
    """API pour les propriétés RDF"""
    properties = RDFProperty.objects.all()
    data = [{
        'uri': prop.uri,
        'label': prop.label,
        'comment': prop.comment,
        'property_type': prop.property_type,
        'domain': [d.label for d in prop.domain.all()],
        'range': [r.label for r in prop.range.all()],
    } for prop in properties]
    return JsonResponse(data, safe=False)

@login_required
@login_required
def api_individuals(request):
    """API pour les individus RDF"""
    individuals = RDFIndividual.objects.all()
    data = [{
        'uri': ind.uri,
        'label': ind.label,
        'comment': ind.comment,
        'rdf_class': ind.rdf_class.label,
        'related_object_type': ind.related_object_type,
        'related_object_id': ind.related_object_id,
    } for ind in individuals]
    return JsonResponse(data, safe=False)

def create_rdf_graph():
    """Crée un graphe RDF à partir des données Django"""
    graph = Graph()

    # Définir les namespaces
    ECOBITE = Namespace("http://example.org/ontologie_vie_durable#")
    graph.bind('ecobite', ECOBITE)
    graph.bind('rdf', RDF)
    graph.bind('rdfs', RDFS)
    graph.bind('owl', OWL)
    graph.bind('xsd', XSD)

    # Ajouter l'ontologie
    ontologie_uri = URIRef("http://example.org/ontologie_vie_durable")
    graph.add((ontologie_uri, RDF.type, OWL.Ontology))
    graph.add((ontologie_uri, RDFS.comment, Literal("Ontologie modélisant les liens entre l'alimentation, les habitudes de vie, l'activité physique et la durabilité environnementale")))
    graph.add((ontologie_uri, RDFS.label, Literal("Ontologie Vie Durable")))

    # Ajouter les classes
    for rdf_class in RDFClass.objects.all():
        class_uri = URIRef(rdf_class.uri)
        graph.add((class_uri, RDF.type, OWL.Class))
        graph.add((class_uri, RDFS.label, Literal(rdf_class.label)))
        if rdf_class.comment:
            graph.add((class_uri, RDFS.comment, Literal(rdf_class.comment)))
        if rdf_class.parent_class:
            parent_uri = URIRef(rdf_class.parent_class.uri)
            graph.add((class_uri, RDFS.subClassOf, parent_uri))

    # Ajouter les propriétés
    for prop in RDFProperty.objects.all():
        prop_uri = URIRef(prop.uri)
        if prop.property_type == 'ObjectProperty':
            graph.add((prop_uri, RDF.type, OWL.ObjectProperty))
        else:
            graph.add((prop_uri, RDF.type, OWL.DatatypeProperty))

        graph.add((prop_uri, RDFS.label, Literal(prop.label)))
        if prop.comment:
            graph.add((prop_uri, RDFS.comment, Literal(prop.comment)))

        # Ajouter domaines et rangs
        for domain in prop.domain.all():
            domain_uri = URIRef(domain.uri)
            graph.add((prop_uri, RDFS.domain, domain_uri))
        for range_cls in prop.range.all():
            range_uri = URIRef(range_cls.uri)
            graph.add((prop_uri, RDFS.range, range_uri))

    # Ajouter les individus et leurs triples
    for individual in RDFIndividual.objects.all():
        individual_uri = URIRef(individual.uri)
        class_uri = URIRef(individual.rdf_class.uri)
        graph.add((individual_uri, RDF.type, class_uri))
        graph.add((individual_uri, RDFS.label, Literal(individual.label)))
        if individual.comment:
            graph.add((individual_uri, RDFS.comment, Literal(individual.comment)))

        # Ajouter les triples
        for triple in individual.triples_as_subject.all():
            predicate_uri = URIRef(triple.predicate.uri)
            if triple.predicate.property_type == 'ObjectProperty':
                object_uri = URIRef(triple.object)
                graph.add((individual_uri, predicate_uri, object_uri))
            else:
                # Datatype property
                if get_xsd_type(triple.object) == 'integer':
                    graph.add((individual_uri, predicate_uri, Literal(int(triple.object), datatype=XSD.integer)))
                elif get_xsd_type(triple.object) == 'float':
                    graph.add((individual_uri, predicate_uri, Literal(float(triple.object), datatype=XSD.float)))
                else:
                    graph.add((individual_uri, predicate_uri, Literal(triple.object, datatype=XSD.string)))

    # Ajouter les données des modèles Django réels
    # Individus Django
    for individu in Individu.objects.all():
        individu_uri = URIRef(f"http://example.org/individu#{individu.id}")
        graph.add((individu_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#Individu")))
        graph.add((individu_uri, RDFS.label, Literal(individu.nom)))
        graph.add((individu_uri, URIRef("http://example.org/ontologie_vie_durable#âge"), Literal(individu.age, datatype=XSD.integer)))
        graph.add((individu_uri, URIRef("http://example.org/ontologie_vie_durable#poids"), Literal(individu.poids, datatype=XSD.float)))
        graph.add((individu_uri, URIRef("http://example.org/ontologie_vie_durable#taille"), Literal(individu.taille, datatype=XSD.float)))
        graph.add((individu_uri, URIRef("http://example.org/ontologie_vie_durable#sexe"), Literal(individu.sexe, datatype=XSD.string)))
        if individu.objectif_sante:
            graph.add((individu_uri, URIRef("http://example.org/ontologie_vie_durable#objectifSanté"), Literal(individu.objectif_sante, datatype=XSD.string)))

    # Aliments Django
    for aliment in Aliment.objects.all():
        aliment_uri = URIRef(f"http://example.org/aliment#{aliment.id}")
        graph.add((aliment_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#Aliment")))
        graph.add((aliment_uri, RDFS.label, Literal(aliment.nom)))
        graph.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#caloriesAliment"), Literal(aliment.calories_aliment, datatype=XSD.float)))
        graph.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#protéines"), Literal(aliment.proteines, datatype=XSD.float)))
        graph.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#glucides"), Literal(aliment.glucides, datatype=XSD.float)))
        graph.add((aliment_uri, URIRef("http://example.org/ontologie_vie_durable#lipides"), Literal(aliment.lipides, datatype=XSD.float)))

    # Activités Django
    for activite in ActiviteExercice.objects.select_related('individu', 'type_exercice').all():
        activite_uri = URIRef(f"http://example.org/activite#{activite.id}")
        graph.add((activite_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#TypeExercice")))
        graph.add((activite_uri, RDFS.label, Literal(f"Activité de {activite.individu.nom}")))
        graph.add((activite_uri, URIRef("http://example.org/ontologie_vie_durable#duréeExercice"), Literal(activite.duree_exercice, datatype=XSD.integer)))
        graph.add((activite_uri, URIRef("http://example.org/ontologie_vie_durable#caloriesBrûlées"), Literal(activite.calories_brulées, datatype=XSD.float)))
        graph.add((activite_uri, URIRef("http://example.org/ontologie_vie_durable#intensitéExercice"), Literal(activite.intensite_exercice, datatype=XSD.string)))

        # Lien vers l'individu
        individu_uri = URIRef(f"http://example.org/individu#{activite.individu.id}")
        graph.add((activite_uri, URIRef("http://example.org/ontologie_vie_durable#effectue"), individu_uri))

    # Scores de bien-être Django
    for score in ScoreBienEtre.objects.select_related('individu').all():
        score_uri = URIRef(f"http://example.org/score#{score.id}")
        graph.add((score_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#ScoreBienÊtre")))
        graph.add((score_uri, RDFS.label, Literal(f"Score de {score.individu.nom}")))
        graph.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#scorePhysique"), Literal(score.score_physique, datatype=XSD.float)))
        graph.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#scoreNutritionnel"), Literal(score.score_nutritionnel, datatype=XSD.float)))

        # Lien vers l'individu
        individu_uri = URIRef(f"http://example.org/individu#{score.individu.id}")
        graph.add((score_uri, URIRef("http://example.org/ontologie_vie_durable#individu"), individu_uri))

    return graph

@login_required
def predefined_queries(request):
    """Retourne les requêtes SPARQL prédéfinies"""
    queries = {
        'individus_reels': {
            'title': 'Individus Django réels',
            'description': 'Tous les individus des modèles Django avec calcul IMC',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?age ?poids ?taille ?sexe
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?individu <http://example.org/ontologie_vie_durable#âge> ?age .
                    ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
                    ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
                    ?individu <http://example.org/ontologie_vie_durable#sexe> ?sexe .
                }
                ORDER BY ?nom
            '''
        },
        'aliments_reels': {
            'title': 'Aliments Django réels',
            'description': 'Tous les aliments avec leurs valeurs nutritionnelles',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
                WHERE {
                    ?aliment rdf:type <http://example.org/ontologie_vie_durable#Aliment> .
                    ?aliment rdfs:label ?nom .
                    ?aliment <http://example.org/ontologie_vie_durable#caloriesAliment> ?calories .
                    ?aliment <http://example.org/ontologie_vie_durable#protéines> ?proteines .
                    ?aliment <http://example.org/ontologie_vie_durable#glucides> ?glucides .
                    ?aliment <http://example.org/ontologie_vie_durable#lipides> ?lipides .
                }
                ORDER BY ?nom
            '''
        },
        'activites_reelles': {
            'title': 'Activités physiques réelles',
            'description': 'Toutes les activités avec leurs métriques',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?activite ?nom ?duree ?calories ?intensite ?individuNom
                WHERE {
                    ?activite rdf:type <http://example.org/ontologie_vie_durable#TypeExercice> .
                    ?activite rdfs:label ?nom .
                    ?activite <http://example.org/ontologie_vie_durable#duréeExercice> ?duree .
                    ?activite <http://example.org/ontologie_vie_durable#caloriesBrûlées> ?calories .
                    ?activite <http://example.org/ontologie_vie_durable#intensitéExercice> ?intensite .
                    ?activite <http://example.org/ontologie_vie_durable#effectue> ?individu .
                    ?individu rdfs:label ?individuNom .
                }
                ORDER BY DESC(?calories)
                LIMIT 10
            '''
        },
        'scores_reels': {
            'title': 'Scores de bien-être réels',
            'description': 'Tous les scores de bien-être avec leurs valeurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?score ?individuNom ?scorePhysique ?scoreNutritionnel
                WHERE {
                    ?score rdf:type <http://example.org/ontologie_vie_durable#ScoreBienÊtre> .
                    ?score rdfs:label ?nom .
                    ?score <http://example.org/ontologie_vie_durable#scorePhysique> ?scorePhysique .
                    ?score <http://example.org/ontologie_vie_durable#scoreNutritionnel> ?scoreNutritionnel .
                    ?score <http://example.org/ontologie_vie_durable#individu> ?individu .
                    ?individu rdfs:label ?individuNom .
                }
                ORDER BY DESC(?scorePhysique)
            '''
        },
        'scores_avec_agregations': {
            'title': 'Analyse des scores avec agrégations',
            'description': 'Scores moyens par individu (requête complexe avec GROUP BY)',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom (AVG(?scoreP) AS ?scorePhysiqueMoyen) (AVG(?scoreN) AS ?scoreNutritionnelMoyen)
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?score rdf:type <http://example.org/ontologie_vie_durable#ScoreBienÊtre> .
                    ?score <http://example.org/ontologie_vie_durable#individu> ?individu .
                    ?score <http://example.org/ontologie_vie_durable#scorePhysique> ?scoreP .
                    ?score <http://example.org/ontologie_vie_durable#scoreNutritionnel> ?scoreN .
                }
                GROUP BY ?individu ?nom
                ORDER BY DESC(?scorePhysiqueMoyen)
            '''
        },
        'individus_imc_calcul': {
            'title': 'Individus avec IMC calculé',
            'description': 'Calcul de l\'IMC pour tous les individus (version simplifiée)',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?age ?poids ?taille
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?individu <http://example.org/ontologie_vie_durable#âge> ?age .
                    ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
                    ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
                }
                ORDER BY DESC(?poids)
            '''
        },
        'individus_imc_avec_calcul': {
            'title': 'Analyse des IMC avec catégories',
            'description': 'Données pour calculer l\'IMC côté client (utilisez les données pour calculer)',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?age ?poids ?taille ?sexe
                WHERE {
                    ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
                    ?individu rdfs:label ?nom .
                    ?individu <http://example.org/ontologie_vie_durable#âge> ?age .
                    ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
                    ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
                    ?individu <http://example.org/ontologie_vie_durable#sexe> ?sexe .
                }
                ORDER BY ?nom
            '''
        },
        'aliments_par_categorie': {
            'title': 'Aliments par catégorie nutritionnelle',
            'description': 'Analyse des apports nutritionnels par type d\'aliment',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?categorie (COUNT(?aliment) AS ?nombre) (AVG(?calories) AS ?caloriesMoyennes) (AVG(?proteines) AS ?proteinesMoyennes)
                WHERE {
                    ?aliment rdf:type <http://example.org/ontologie_vie_durable#Aliment> .
                    ?aliment rdfs:label ?nom .
                    ?aliment <http://example.org/ontologie_vie_durable#caloriesAliment> ?calories .
                    ?aliment <http://example.org/ontologie_vie_durable#protéines> ?proteines .

                    # Déduire la catégorie du nom (simplification)
                    BIND (IF(CONTAINS(LCASE(?nom), "pomme"), "Fruit",
                           IF(CONTAINS(LCASE(?nom), "banane"), "Fruit",
                           IF(CONTAINS(LCASE(?nom), "brocoli"), "Légume",
                           IF(CONTAINS(LCASE(?nom), "carotte"), "Légume",
                           IF(CONTAINS(LCASE(?nom), "riz"), "Céréale",
                           IF(CONTAINS(LCASE(?nom), "pain"), "Céréale",
                           IF(CONTAINS(LCASE(?nom), "poulet"), "Viande",
                           IF(CONTAINS(LCASE(?nom), "boeuf"), "Viande",
                           IF(CONTAINS(LCASE(?nom), "yaourt"), "Laitier",
                           IF(CONTAINS(LCASE(?nom), "fromage"), "Laitier", "Autre"))))))))) AS ?categorie)
                }
                GROUP BY ?categorie
                ORDER BY DESC(?nombre)
            '''
        }
    }

    return JsonResponse(queries)

@login_required
def sparql_insert_view(request):
    """Vue pour insérer des données via SPARQL INSERT (similaire au code Java)"""
    if request.method == 'POST':
        data_type = request.POST.get('data_type', '')

        if data_type == 'aliment':
            result = add_new_aliment_rdf({
                'id': request.POST.get('id', 0),
                'nom': request.POST.get('nom', ''),
                'categorie': request.POST.get('categorie', ''),
                'calories_aliment': float(request.POST.get('calories_aliment', 0)),
                'proteines': float(request.POST.get('proteines', 0)),
                'glucides': float(request.POST.get('glucides', 0)),
                'lipides': float(request.POST.get('lipides', 0))
            })
        elif data_type == 'activity':
            result = add_new_activity_rdf({
                'id': request.POST.get('id', 0),
                'individu_nom': request.POST.get('individu_nom', ''),
                'individu_id': request.POST.get('individu_id', 0),
                'duree_exercice': int(request.POST.get('duree_exercice', 0)),
                'calories_brulées': float(request.POST.get('calories_brulées', 0)),
                'intensite_exercice': request.POST.get('intensite_exercice', '')
            })
        elif data_type == 'score':
            result = add_new_score_rdf({
                'id': request.POST.get('id', 0),
                'individu_nom': request.POST.get('individu_nom', ''),
                'individu_id': request.POST.get('individu_id', 0),
                'score_physique': float(request.POST.get('score_physique', 0)),
                'score_nutritionnel': float(request.POST.get('score_nutritionnel', 0))
            })
        elif data_type == 'sync_all':
            result = sync_django_to_rdf()
        else:
            result = {'success': False, 'message': 'Type de données non supporté'}

        return JsonResponse(result)

    # Affichage du formulaire
    context = {
        'individus': Individu.objects.all(),
        'aliments': Aliment.objects.all(),
    }
    return render(request, 'ontologie/sparql_insert.html', context)
