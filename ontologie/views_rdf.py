from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from .models import Individu, Aliment, TypeExercice, RecommandationHybride, rdf_graph, ECOBITE
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
import json
import os

@login_required
def index(request):
    """Vue principale de l'ontologie"""
    # Count RDF classes and individuals from the graph
    classes_count = len(list(rdf_graph.subjects(RDF.type, OWL.Class)))
    properties_count = len(list(rdf_graph.subjects(RDF.type, OWL.ObjectProperty))) + len(list(rdf_graph.subjects(RDF.type, OWL.DatatypeProperty)))
    individuals_count = len(list(rdf_graph.subjects(RDF.type, None))) - classes_count - properties_count

    context = {
        'classes_count': classes_count,
        'properties_count': properties_count,
        'individuals_count': individuals_count,
        'triples_count': len(rdf_graph),
        'ontology_uri': 'http://example.org/ontologie_vie_durable',
    }
    return render(request, 'ontologie/index.html', context)

@login_required
def rdf_export(request):
    """Export des données en RDF/XML"""
    return HttpResponse(rdf_graph.serialize(format='xml'), content_type='application/rdf+xml')

@login_required
def rdf_turtle_export(request):
    """Export des données en Turtle"""
    return HttpResponse(rdf_graph.serialize(format='turtle'), content_type='text/turtle')

@login_required
def rdf_jsonld_export(request):
    """Export des données en JSON-LD"""
    return JsonResponse(json.loads(rdf_graph.serialize(format='json-ld')), safe=False)

@login_required
def api_classes(request):
    """API pour les classes RDF"""
    classes = []
    for subject in rdf_graph.subjects(RDF.type, OWL.Class):
        label = str(list(rdf_graph.objects(subject, RDFS.label))[0]) if list(rdf_graph.objects(subject, RDFS.label)) else str(subject).split('#')[-1]
        comment = str(list(rdf_graph.objects(subject, RDFS.comment))[0]) if list(rdf_graph.objects(subject, RDFS.comment)) else ""

        # Check for subclasses
        subclasses = []
        for obj in rdf_graph.objects(subject, RDFS.subClassOf):
            if obj != subject:  # Avoid self-references
                sub_label = str(list(rdf_graph.objects(obj, RDFS.label))[0]) if list(rdf_graph.objects(obj, RDFS.label)) else str(obj).split('#')[-1]
                subclasses.append(sub_label)

        classes.append({
            'uri': str(subject),
            'label': label,
            'comment': comment,
            'subclasses': subclasses,
        })
    return JsonResponse(classes, safe=False)

@login_required
def api_properties(request):
    """API pour les propriétés RDF"""
    properties = []

    # Object Properties
    for subject in rdf_graph.subjects(RDF.type, OWL.ObjectProperty):
        label = str(list(rdf_graph.objects(subject, RDFS.label))[0]) if list(rdf_graph.objects(subject, RDFS.label)) else str(subject).split('#')[-1]
        comment = str(list(rdf_graph.objects(subject, RDFS.comment))[0]) if list(rdf_graph.objects(subject, RDFS.comment)) else ""

        domains = []
        for domain in rdf_graph.objects(subject, RDFS.domain):
            domain_label = str(list(rdf_graph.objects(domain, RDFS.label))[0]) if list(rdf_graph.objects(domain, RDFS.label)) else str(domain).split('#')[-1]
            domains.append(domain_label)

        ranges = []
        for range_cls in rdf_graph.objects(subject, RDFS.range):
            range_label = str(list(rdf_graph.objects(range_cls, RDFS.label))[0]) if list(rdf_graph.objects(range_cls, RDFS.label)) else str(range_cls).split('#')[-1]
            ranges.append(range_label)

        properties.append({
            'uri': str(subject),
            'label': label,
            'comment': comment,
            'type': 'ObjectProperty',
            'domain': domains,
            'range': ranges,
        })

    # Datatype Properties
    for subject in rdf_graph.subjects(RDF.type, OWL.DatatypeProperty):
        label = str(list(rdf_graph.objects(subject, RDFS.label))[0]) if list(rdf_graph.objects(subject, RDFS.label)) else str(subject).split('#')[-1]
        comment = str(list(rdf_graph.objects(subject, RDFS.comment))[0]) if list(rdf_graph.objects(subject, RDFS.comment)) else ""

        domains = []
        for domain in rdf_graph.objects(subject, RDFS.domain):
            domain_label = str(list(rdf_graph.objects(domain, RDFS.label))[0]) if list(rdf_graph.objects(domain, RDFS.label)) else str(domain).split('#')[-1]
            domains.append(domain_label)

        ranges = []
        for range_cls in rdf_graph.objects(subject, RDFS.range):
            range_label = str(list(rdf_graph.objects(range_cls, RDFS.label))[0]) if list(rdf_graph.objects(range_cls, RDFS.label)) else str(range_cls).split('#')[-1]
            ranges.append(range_label)

        properties.append({
            'uri': str(subject),
            'label': label,
            'comment': comment,
            'type': 'DatatypeProperty',
            'domain': domains,
            'range': ranges,
        })

    return JsonResponse(properties, safe=False)

@login_required
def api_individuals(request):
    """API pour les individus RDF"""
    individuals = []

    # Get all individuals (anything that has a type that's not a class or property)
    all_subjects = set()
    for s, p, o in rdf_graph:
        all_subjects.add(s)
        all_subjects.add(o)

    # Filter out classes and properties
    classes = set(rdf_graph.subjects(RDF.type, OWL.Class))
    properties = set(rdf_graph.subjects(RDF.type, OWL.ObjectProperty)) | set(rdf_graph.subjects(RDF.type, OWL.DatatypeProperty))

    individual_uris = all_subjects - classes - properties

    for individual_uri in individual_uris:
        # Get the type of this individual
        types = list(rdf_graph.objects(individual_uri, RDF.type))
        if not types:
            continue

        main_type = types[0]
        type_label = str(list(rdf_graph.objects(main_type, RDFS.label))[0]) if list(rdf_graph.objects(main_type, RDFS.label)) else str(main_type).split('#')[-1]

        label = str(list(rdf_graph.objects(individual_uri, RDFS.label))[0]) if list(rdf_graph.objects(individual_uri, RDFS.label)) else str(individual_uri).split('#')[-1]
        comment = str(list(rdf_graph.objects(individual_uri, RDFS.comment))[0]) if list(rdf_graph.objects(individual_uri, RDFS.comment)) else ""

        individuals.append({
            'uri': str(individual_uri),
            'label': label,
            'comment': comment,
            'type': type_label,
            'rdf_class': str(main_type),
        })

    return JsonResponse(individuals, safe=False)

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
            # Execute the query on our RDF graph
            results = list(rdf_graph.query(query))

            if query_format == 'json':
                # Convert results to JSON format
                results_data = []
                variables = []

                # Get variables from the first result
                if results:
                    first_result = results[0]
                    if hasattr(first_result, 'vars'):
                        variables = [str(v) for v in first_result.vars]
                    else:
                        # If no vars attribute, infer from the result structure
                        variables = ['result'] if isinstance(first_result, tuple) and len(first_result) == 1 else [f'var{i}' for i in range(len(first_result) if isinstance(first_result, tuple) else 1)]

                # Convert each result
                for row in results:
                    result_dict = {}
                    if isinstance(row, tuple):
                        for i, value in enumerate(row):
                            var_name = variables[i] if i < len(variables) else f'var{i}'
                            if isinstance(value, URIRef):
                                result_dict[var_name] = {
                                    'type': 'uri',
                                    'value': str(value)
                                }
                            else:
                                result_dict[var_name] = {
                                    'type': 'literal',
                                    'value': str(value)
                                }
                    else:
                        result_dict['result'] = {
                            'type': 'literal',
                            'value': str(row)
                        }
                    results_data.append(result_dict)

                return JsonResponse({
                    'results': results_data,
                    'variables': variables,
                    'count': len(results)
                })
            else:
                # Return XML format
                xml_output = rdf_graph.serialize(format='xml')
                return HttpResponse(xml_output, content_type='application/rdf+xml')

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def sparql_endpoint(request):
    """Endpoint SPARQL compatible avec les standards W3C"""
    if request.method == 'GET':
        query = request.GET.get('query', '')
        format_param = request.GET.get('format', 'json')
    elif request.method == 'POST':
        query = request.POST.get('query', '')
        format_param = request.POST.get('format', 'json')
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        results = list(rdf_graph.query(query))

        if format_param == 'json':
            # Standard SPARQL JSON format
            response_data = {
                'head': {'vars': []},
                'results': {'bindings': []}
            }

            # Get variables from first result
            if results and hasattr(results[0], 'vars'):
                response_data['head']['vars'] = [str(v) for v in results[0].vars]
            else:
                # Infer variables
                if results and isinstance(results[0], tuple):
                    response_data['head']['vars'] = [f'var{i}' for i in range(len(results[0]))]
                else:
                    response_data['head']['vars'] = ['result']

            # Convert results
            for row in results:
                binding = {}
                if isinstance(row, tuple):
                    for i, value in enumerate(row):
                        var_name = response_data['head']['vars'][i] if i < len(response_data['head']['vars']) else f'var{i}'
                        if isinstance(value, URIRef):
                            binding[var_name] = {
                                'type': 'uri',
                                'value': str(value)
                            }
                        else:
                            binding[var_name] = {
                                'type': 'literal',
                                'value': str(value)
                            }
                else:
                    binding['result'] = {
                        'type': 'literal',
                        'value': str(row)
                    }
                response_data['results']['bindings'].append(binding)

            return JsonResponse(response_data)
        else:
            return JsonResponse({'error': 'Format not supported'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def predefined_queries(request):
    """Retourne les requêtes SPARQL prédéfinies"""
    queries = {
        'ontology_overview': {
            'title': 'Vue d\'ensemble de l\'ontologie',
            'description': 'Classes, propriétés et individus de l\'ontologie',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
                PREFIX owl: <http://www.w3.org/2002/07/owl#>

                SELECT ?type (COUNT(?item) AS ?count)
                WHERE {
                    {
                        ?item rdf:type owl:Class .
                        BIND ("Classes" AS ?type)
                    }
                    UNION
                    {
                        ?item rdf:type owl:ObjectProperty .
                        BIND ("ObjectProperties" AS ?type)
                    }
                    UNION
                    {
                        ?item rdf:type owl:DatatypeProperty .
                        BIND ("DatatypeProperties" AS ?type)
                    }
                    UNION
                    {
                        ?item rdf:type ?class .
                        ?class rdf:type owl:Class .
                        FILTER (?item != ?class)
                        BIND ("Individuals" AS ?type)
                    }
                }
                GROUP BY ?type
                ORDER BY ?type
            '''
        },
        'individuals_overview': {
            'title': 'Individus avec caractéristiques',
            'description': 'Tous les individus avec leurs propriétés principales',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?type ?age ?poids ?taille ?sexe ?objectif
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?nom .
                    OPTIONAL { ?individu ecobite:âge ?age . }
                    OPTIONAL { ?individu ecobite:poids ?poids . }
                    OPTIONAL { ?individu ecobite:taille ?taille . }
                    OPTIONAL { ?individu ecobite:sexe ?sexe . }
                    OPTIONAL { ?individu ecobite:objectifSanté ?objectif . }
                }
                ORDER BY ?nom
            '''
        },
        'food_nutrition': {
            'title': 'Analyse nutritionnelle des aliments',
            'description': 'Composition nutritionnelle de tous les aliments',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
                WHERE {
                    ?aliment rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Aliment .
                    ?aliment rdfs:label ?nom .
                    OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
                    OPTIONAL { ?aliment ecobite:protéines ?proteines . }
                    OPTIONAL { ?aliment ecobite:glucides ?glucides . }
                    OPTIONAL { ?aliment ecobite:lipides ?lipides . }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'exercise_analysis': {
            'title': 'Analyse des activités physiques',
            'description': 'Exercices avec calories brûlées et intensité',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?exercice ?nom ?duree ?calories ?intensite ?individuNom
                WHERE {
                    ?exercice rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:TypeExercice .
                    ?exercice rdfs:label ?nom .
                    OPTIONAL { ?exercice ecobite:duréeExercice ?duree . }
                    OPTIONAL { ?exercice ecobite:caloriesBrûlées ?calories . }
                    OPTIONAL { ?exercice ecobite:intensitéExercice ?intensite . }
                    OPTIONAL {
                        ?exercice ecobite:effectue ?individu .
                        ?individu rdfs:label ?individuNom .
                    }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'sustainability_impact': {
            'title': 'Impact sur la durabilité',
            'description': 'Empreinte carbone et saisonnalité',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?item ?nom ?empreinte ?saisonnalite
                WHERE {
                    {
                        ?item rdf:type ?type .
                        ?type rdfs:subClassOf* ecobite:DurabilitéLifestyle .
                        ?item rdfs:label ?nom .
                        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
                        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
                    }
                }
                ORDER BY ?nom
            '''
        },
        'recommendations_analysis': {
            'title': 'Analyse des recommandations',
            'description': 'Recommandations personnalisées et leurs composants',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?recommandation ?nom ?type ?individuNom
                WHERE {
                    ?recommandation rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:RecommandationHybride .
                    ?recommandation rdfs:label ?nom .
                    OPTIONAL {
                        ?recommandation ecobite:reçoit ?individu .
                        ?individu rdfs:label ?individuNom .
                    }
                }
                ORDER BY ?nom
            '''
        }
    }

    return JsonResponse(queries)

@login_required
def add_individual(request):
    """Ajouter un nouvel individu via formulaire"""
    if request.method == 'POST':
        # Create new individual using RDF models
        individu = Individu()
        individu.prenom = request.POST.get('prenom', '')
        individu.nom = request.POST.get('nom', '')
        individu.age = int(request.POST.get('age', 0))
        individu.poids = float(request.POST.get('poids', 0))
        individu.taille = float(request.POST.get('taille', 0))
        individu.sexe = request.POST.get('sexe', '')
        individu.objectif_sante = request.POST.get('objectif_sante', '')

        try:
            individu.save()
            return JsonResponse({'success': True, 'message': 'Individu ajouté avec succès'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

    return render(request, 'ontologie/add_individual.html')

@login_required
def add_food(request):
    """Ajouter un aliment via formulaire"""
    if request.method == 'POST':
        # Create new food item using RDF models
        aliment = Aliment()
        aliment.nom = request.POST.get('nom', '')
        aliment.calories = float(request.POST.get('calories', 0))
        aliment.proteines = float(request.POST.get('proteines', 0))
        aliment.glucides = float(request.POST.get('glucides', 0))
        aliment.lipides = float(request.POST.get('lipides', 0))

        try:
            aliment.save()
            return JsonResponse({'success': True, 'message': 'Aliment ajouté avec succès'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

    return render(request, 'ontologie/add_food.html')

def create_rdf_graph_from_models():
    """Create RDF graph from current RDF models"""
    return rdf_graph

# Keep some utility functions for backward compatibility
def generate_rdf_xml():
    """Legacy function - use rdf_export view instead"""
    return rdf_graph.serialize(format='xml')

def generate_turtle():
    """Legacy function - use rdf_turtle_export view instead"""
    return rdf_graph.serialize(format='turtle')

def generate_jsonld():
    """Legacy function - use rdf_jsonld_export view instead"""
    return json.loads(rdf_graph.serialize(format='json-ld'))
