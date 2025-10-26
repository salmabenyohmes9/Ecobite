from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import Individu, Aliment, TypeExercice, RecommandationHybride, rdf_graph, ECOBITE
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
import json
import os

@login_required
def index(request):
    """Vue principale de l'ontologie"""
    # Count RDF classes and individuals from the graph using the same logic as API
    classes_count = len(list(rdf_graph.subjects(RDF.type, OWL.Class)))
    properties_count = len(list(rdf_graph.subjects(RDF.type, OWL.ObjectProperty))) + len(list(rdf_graph.subjects(RDF.type, OWL.DatatypeProperty)))

    # Count only meaningful individuals (same logic as API)
    main_classes = [
        'http://example.org/ontologie_vie_durable#Individu',
        'http://example.org/ontologie_vie_durable#Aliment',
        'http://example.org/ontologie_vie_durable#TypeExercice'
    ]

    # Also include wellness-related classes
    wellness_classes = [
        'http://example.org/ontologie_vie_durable#ScoreBienÊtre',
        'http://example.org/ontologie_vie_durable#ScorePhysique',
        'http://example.org/ontologie_vie_durable#ScoreNutritionnel',
        'http://example.org/ontologie_vie_durable#RecommandationHybride',
        'http://example.org/ontologie_vie_durable#PlanExercice',
        'http://example.org/ontologie_vie_durable#PlanNutritionnel'
    ]

    # Also include subclasses of main classes
    all_main_classes = set(main_classes + wellness_classes)

    # Find all subclasses of our main classes
    for main_class in main_classes + wellness_classes:
        main_class_uri = URIRef(main_class)
        # Find direct subclasses
        for subclass in rdf_graph.subjects(RDFS.subClassOf, main_class_uri):
            all_main_classes.add(str(subclass))
        # Find indirect subclasses (subclasses of subclasses)
        for subclass in rdf_graph.subjects(RDFS.subClassOf, None):
            for super_class in rdf_graph.objects(subclass, RDFS.subClassOf):
                if str(super_class) in all_main_classes:
                    all_main_classes.add(str(subclass))

    individuals_count = 0
    processed_individuals = set()  # To track and avoid duplicates
    for individual_uri in rdf_graph.subjects(None, None):
        types = list(rdf_graph.objects(individual_uri, RDF.type))
        is_main_individual = False

        for individual_type in types:
            if str(individual_type) in all_main_classes:
                is_main_individual = True
                break

        if is_main_individual:
            individual_key = str(individual_uri)
            if individual_key not in processed_individuals:
                individuals_count += 1
                processed_individuals.add(individual_key)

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

@csrf_exempt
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

@csrf_exempt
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

@csrf_exempt
def api_individuals(request):
    """API pour les individus RDF - inclut les instances spécialisées avec leurs propriétés"""
    individuals = []

    # Define the main ontology classes we want to show individuals for (only core entities)
    main_classes = [
        'http://example.org/ontologie_vie_durable#Individu',
        'http://example.org/ontologie_vie_durable#Aliment',
        'http://example.org/ontologie_vie_durable#TypeExercice'
    ]

    # Also include subclasses of main classes
    all_main_classes = set(main_classes)

    # Find all subclasses of our main classes
    for main_class in main_classes:
        main_class_uri = URIRef(main_class)
        # Find direct subclasses
        for subclass in rdf_graph.subjects(RDFS.subClassOf, main_class_uri):
            all_main_classes.add(str(subclass))
        # Find indirect subclasses (subclasses of subclasses)
        for subclass in rdf_graph.subjects(RDFS.subClassOf, None):
            for super_class in rdf_graph.objects(subclass, RDFS.subClassOf):
                if str(super_class) in all_main_classes:
                    all_main_classes.add(str(subclass))

    # Also include ScoreBienÊtre and other wellness-related classes
    wellness_classes = [
        'http://example.org/ontologie_vie_durable#ScoreBienÊtre',
        'http://example.org/ontologie_vie_durable#ScorePhysique',
        'http://example.org/ontologie_vie_durable#ScoreNutritionnel',
        'http://example.org/ontologie_vie_durable#RecommandationHybride',
        'http://example.org/ontologie_vie_durable#PlanExercice',
        'http://example.org/ontologie_vie_durable#PlanNutritionnel'
    ]
    all_main_classes.update(set(wellness_classes))

    # Get individuals that belong to our main classes or their subclasses
    processed_individuals = set()  # To track and avoid duplicates

    for individual_uri in rdf_graph.subjects(None, None):
        # Get all types for this individual
        types = list(rdf_graph.objects(individual_uri, RDF.type))

        # Check if this individual belongs to one of our main classes or subclasses
        is_main_individual = False
        main_type = None
        most_specific_type = None

        for individual_type in types:
            if str(individual_type) in all_main_classes:
                is_main_individual = True
                # Choose the most specific type (subclass over main class)
                if most_specific_type is None or str(individual_type) != str(types[0]):
                    most_specific_type = individual_type

        if not is_main_individual:
            continue

        # Skip if already processed (avoids duplicates)
        individual_key = str(individual_uri)
        if individual_key in processed_individuals:
            continue
        processed_individuals.add(individual_key)

        main_type = most_specific_type or types[0]

        # Get individual properties
        label = str(list(rdf_graph.objects(individual_uri, RDFS.label))[0]) if list(rdf_graph.objects(individual_uri, RDFS.label)) else str(individual_uri).split('#')[-1]
        comment = str(list(rdf_graph.objects(individual_uri, RDFS.comment))[0]) if list(rdf_graph.objects(individual_uri, RDFS.comment)) else ""

        # Get additional properties based on type using exact URIs
        properties = {}

        # For Individu (Person) - extract properties from base individual or related instances
        if 'Individu' in str(main_type) or str(main_type).endswith('#Individu'):
            # Check for properties on this individual or related instances
            base_name = label.split('Score')[0].split('Plan')[0].split('Yoga')[0].split('Course')[0].strip()

            # Look for related instances that might have properties
            related_properties = {}

            # Search for any instance that starts with the base name
            for related_uri in rdf_graph.subjects(None, None):
                related_label = str(list(rdf_graph.objects(related_uri, RDFS.label))[0]) if list(rdf_graph.objects(related_uri, RDFS.label)) else ''
                if base_name in related_label and base_name != related_label:
                    # Get properties from this related instance
                    for s, p, o in rdf_graph:
                        if s == related_uri and 'example.org' in str(p):
                            prop_name = str(p).split('#')[-1]
                            related_properties[prop_name] = str(o)

            properties = related_properties

        # For Aliment (Food) - extract properties correctly using exact URIs
        elif 'Aliment' in str(main_type) or str(main_type).endswith('#Aliment'):
            # Get all properties for this individual using exact URIs
            calories_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#caloriesAliment')))
            proteines_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#protéines')))
            glucides_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#glucides')))
            lipides_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#lipides')))

            properties = {
                'calories': str(calories_values[0]) if calories_values else '',
                'proteines': str(proteines_values[0]) if proteines_values else '',
                'glucides': str(glucides_values[0]) if glucides_values else '',
                'lipides': str(lipides_values[0]) if lipides_values else ''
            }

        # For TypeExercice (Exercise) - extract properties correctly using exact URIs
        elif 'TypeExercice' in str(main_type) or str(main_type).endswith('#TypeExercice'):
            # Get all properties for this individual using exact URIs
            duree_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#duréeExercice')))
            calories_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#caloriesBrûlées')))
            intensite_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#intensitéExercice')))

            properties = {
                'duree': str(duree_values[0]) if duree_values else '',
                'calories': str(calories_values[0]) if calories_values else '',
                'intensite': str(intensite_values[0]) if intensite_values else ''
            }

        # For wellness scores and plans - extract properties directly
        else:
            # Get all properties for this individual using exact URIs
            for s, p, o in rdf_graph:
                if s == individual_uri and 'example.org' in str(p):
                    prop_name = str(p).split('#')[-1]
                    properties[prop_name] = str(o)

        individuals.append({
            'uri': str(individual_uri),
            'label': label,
            'comment': comment,
            'type': str(main_type).split('#')[-1],
            'rdf_class': str(main_type),
            'properties': properties
        })

    return JsonResponse(individuals, safe=False)


@login_required
def api_classes_view(request):
    """Vue moderne pour afficher les classes RDF"""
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
            'type': 'Class',
            'subclasses': subclasses,
        })

    # Get properties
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

    # Combine classes and properties
    all_items = classes + properties

    # Calculate statistics
    owl_classes = len(classes)
    object_properties = len([p for p in properties if p['type'] == 'ObjectProperty'])
    datatype_properties = len([p for p in properties if p['type'] == 'DatatypeProperty'])

    context = {
        'classes': all_items,
        'owl_classes': owl_classes,
        'object_properties': object_properties,
        'datatype_properties': datatype_properties,
        'properties': properties,
    }

    return render(request, 'ontologie/api_classes.html', context)


@login_required
def sparql_interface(request):
    """Interface web pour les requêtes SPARQL"""
    return render(request, 'ontologie/sparql.html')


@csrf_exempt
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


@csrf_exempt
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

    # Validate query is not empty
    if not query or query.strip() == '':
        return JsonResponse({
            'error': 'Query parameter is required',
            'usage': 'Send a GET or POST request with query parameter containing a valid SPARQL query',
            'example': 'SELECT * WHERE { ?s ?p ?o } LIMIT 10'
        }, status=400)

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


@csrf_exempt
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


@login_required
@csrf_exempt
def semantic_results(request):
    """Semantic query results view with enhanced display"""
    query = request.GET.get('query', '')
    error = None
    results = []
    variables = []
    results_count = 0
    execution_time = '< 1s'

    if query:
        try:
            # Execute the query
            query_results = list(rdf_graph.query(query))

            # Format results for display
            if query_results:
                if hasattr(query_results[0], 'vars'):
                    # SPARQL ResultRow format
                    variables = [str(v) for v in query_results[0].vars]
                    results = []
                    for row in query_results:
                        result_dict = {}
                        for var in variables:
                            value = getattr(row, var)
                            if isinstance(value, URIRef):
                                result_dict[var] = {
                                    'type': 'uri',
                                    'value': str(value)
                                }
                            else:
                                result_dict[var] = {
                                    'type': 'literal',
                                    'value': str(value)
                                }
                        results.append(result_dict)
                else:
                    # Simple format
                    results = [{'result': str(r)} for r in query_results]
                    variables = ['result']

            results_count = len(results)

        except Exception as e:
            error = str(e)

    context = {
        'query': query,
        'variables': variables,
        'results': results,
        'results_count': results_count,
        'execution_time': execution_time,
        'results_json': json.dumps({
            'head': {'vars': variables},
            'results': {'bindings': results}
        }),
        'variables_json': json.dumps(variables),
        'error': error
    }

    return render(request, 'ontologie/semantic/results.html', context)


@login_required
def api_individuals_view(request):
    """Vue moderne pour afficher les individus RDF"""
    individuals = []

    # Define the main ontology classes we want to show individuals for (only core entities)
    main_classes = [
        'http://example.org/ontologie_vie_durable#Individu',
        'http://example.org/ontologie_vie_durable#Aliment',
        'http://example.org/ontologie_vie_durable#TypeExercice'
    ]

    # Also include wellness-related classes
    wellness_classes = [
        'http://example.org/ontologie_vie_durable#ScoreBienÊtre',
        'http://example.org/ontologie_vie_durable#ScorePhysique',
        'http://example.org/ontologie_vie_durable#ScoreNutritionnel',
        'http://example.org/ontologie_vie_durable#RecommandationHybride',
        'http://example.org/ontologie_vie_durable#PlanExercice',
        'http://example.org/ontologie_vie_durable#PlanNutritionnel'
    ]

    # Also include subclasses of main classes
    all_main_classes = set(main_classes + wellness_classes)

    # Find all subclasses of our main classes
    for main_class in main_classes + wellness_classes:
        main_class_uri = URIRef(main_class)
        # Find direct subclasses
        for subclass in rdf_graph.subjects(RDFS.subClassOf, main_class_uri):
            all_main_classes.add(str(subclass))
        # Find indirect subclasses (subclasses of subclasses)
        for subclass in rdf_graph.subjects(RDFS.subClassOf, None):
            for super_class in rdf_graph.objects(subclass, RDFS.subClassOf):
                if str(super_class) in all_main_classes:
                    all_main_classes.add(str(subclass))

    # Get individuals that belong to our main classes or their subclasses
    processed_individuals = set()  # To track and avoid duplicates

    for individual_uri in rdf_graph.subjects(None, None):
        # Get all types for this individual
        types = list(rdf_graph.objects(individual_uri, RDF.type))

        # Check if this individual belongs to one of our main classes or subclasses
        is_main_individual = False
        main_type = None
        most_specific_type = None

        for individual_type in types:
            if str(individual_type) in all_main_classes:
                is_main_individual = True
                # Choose the most specific type (subclass over main class)
                if most_specific_type is None or str(individual_type) != str(types[0]):
                    most_specific_type = individual_type

        if not is_main_individual:
            continue

        # Skip if already processed (avoids duplicates)
        individual_key = str(individual_uri)
        if individual_key in processed_individuals:
            continue
        processed_individuals.add(individual_key)

        main_type = most_specific_type or types[0]

        # Get individual properties
        label = str(list(rdf_graph.objects(individual_uri, RDFS.label))[0]) if list(rdf_graph.objects(individual_uri, RDFS.label)) else str(individual_uri).split('#')[-1]
        comment = str(list(rdf_graph.objects(individual_uri, RDFS.comment))[0]) if list(rdf_graph.objects(individual_uri, RDFS.comment)) else ""

        # Get additional properties based on type using exact URIs
        properties = {}

        # For Individu (Person) - extract properties correctly using exact URIs
        if 'Individu' in str(main_type) or str(main_type).endswith('#Individu'):
            # Get all properties for this individual using exact URIs with Unicode escapes
            age_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#âge')))
            poids_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#poids')))
            taille_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#taille')))
            sexe_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#sexe')))
            objectif_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#objectifSanté')))

            properties = {
                'age': str(age_values[0]) if age_values else '',
                'poids': str(poids_values[0]) if poids_values else '',
                'taille': str(taille_values[0]) if taille_values else '',
                'sexe': str(sexe_values[0]) if sexe_values else '',
                'objectif': str(objectif_values[0]) if objectif_values else ''
            }

        # For Aliment (Food) - extract properties correctly using exact URIs
        elif 'Aliment' in str(main_type) or str(main_type).endswith('#Aliment'):
            # Get all properties for this individual using exact URIs
            calories_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#caloriesAliment')))
            proteines_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#protéines')))
            glucides_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#glucides')))
            lipides_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#lipides')))

            properties = {
                'calories': str(calories_values[0]) if calories_values else '',
                'proteines': str(proteines_values[0]) if proteines_values else '',
                'glucides': str(glucides_values[0]) if glucides_values else '',
                'lipides': str(lipides_values[0]) if lipides_values else ''
            }

        # For TypeExercice (Exercise) - extract properties correctly using exact URIs
        elif 'TypeExercice' in str(main_type) or str(main_type).endswith('#TypeExercice'):
            # Get all properties for this individual using exact URIs
            duree_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#duréeExercice')))
            calories_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#caloriesBrûlées')))
            intensite_values = list(rdf_graph.objects(individual_uri, URIRef('http://example.org/ontologie_vie_durable#intensitéExercice')))

            properties = {
                'duree': str(duree_values[0]) if duree_values else '',
                'calories': str(calories_values[0]) if calories_values else '',
                'intensite': str(intensite_values[0]) if intensite_values else ''
            }

        # For wellness scores and plans - extract properties directly
        else:
            # Get all properties for this individual using exact URIs
            for s, p, o in rdf_graph:
                if s == individual_uri and 'example.org' in str(p):
                    prop_name = str(p).split('#')[-1]
                    properties[prop_name] = str(o)

        individuals.append({
            'uri': str(individual_uri),
            'label': label,
            'comment': comment,
            'type': str(main_type).split('#')[-1],
            'rdf_class': str(main_type),
            'properties': properties
        })

    # Calculate statistics
    type_counts = {}
    individuals_with_props = 0
    total_properties = 0

    for ind in individuals:
        type_counts[ind['type']] = type_counts.get(ind['type'], 0) + 1
        if ind['properties']:
            individuals_with_props += 1
            total_properties += len([p for p in ind['properties'].values() if p])

    context = {
        'individuals': individuals,
        'type_counts': type_counts,
        'individuals_with_props': individuals_with_props,
        'total_properties': total_properties,
    }

    return render(request, 'ontologie/api_individuals.html', context)


# End of file - all functions are properly defined above
