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
            # Sanitize query: remove BOM and zero-width/invisible chars
            if query:
                # Common invisible characters including BOM, zero-width space/joiners, arrows, misc symbols
                invisible_ranges = [
                    '\ufeff',  # BOM
                    '\u200b', '\u200c', '\u200d', '\u2060',  # zero-width
                ]
                for ch in invisible_ranges:
                    query = query.replace(ch, '')
                # Remove other control characters except tabs/newlines
                query = ''.join(c for c in query if (c == '\t' or c == '\n' or c >= ' '))
                # Strip full-line comments starting with '#'
                import re
                query = re.sub(r'(?m)^[ \t]*#.*$', '', query)
                # Collapse multiple blank lines
                query = re.sub(r'\n{3,}', '\n\n', query).strip()
                # Ensure ecobite prefix exists (auto-inject if missing)
                if 'PREFIX ecobite:' not in query:
                    query = (
                        'PREFIX ecobite: <http://example.org/ontologie_vie_durable#>\n' + query
                    )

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
                            # Return flat string values expected by frontend
                            result_dict[var_name] = str(value)
                    else:
                        result_dict['result'] = str(row)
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
            # Return a structured error without strict 400 to avoid UI hard failures
            return JsonResponse({
                'error': 'SPARQL parsing/execution error',
                'details': str(e),
                'hint': 'Vérifiez les PREFIX et les caractères invisibles; la page a tenté de corriger automatiquement.'
            }, status=200)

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
            'title': 'Utilisateurs EcoBites - Profils Complets',
            'description': 'Tous les utilisateurs de votre application avec calcul IMC',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?age ?poids ?taille ?sexe ?objectif
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    OPTIONAL { ?individu rdfs:label ?nom . }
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
            'title': 'Aliments EcoBites - Analyse Nutritionnelle',
            'description': 'Base de données nutritionnelle de votre application',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?aliment ?nom ?calories ?proteines ?glucides ?lipides
                WHERE {
                    ?aliment rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Aliment .
                    OPTIONAL { ?aliment rdfs:label ?nom . }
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
            'title': 'Aspects de Durabilité - EcoBites',
            'description': 'Données complètes de durabilité depuis votre application',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?item ?nom ?type ?empreinte ?saisonnalite
                WHERE {
                    {
                        ?item rdf:type ecobite:FaibleEmpreinteCarbone .
                        BIND("Faible Empreinte" AS ?type)
                    }
                    UNION
                    {
                        ?item rdf:type ecobite:AlimentsDeSaison .
                        BIND("Aliments de Saison" AS ?type)
                    }
                    UNION
                    {
                        ?item rdf:type ecobite:DurabilitéLifestyle .
                        BIND("Durabilité Lifestyle" AS ?type)
                    }
                    OPTIONAL { ?item rdfs:label ?nom . }
                    OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
                    OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
                }
                ORDER BY ?type ?nom
            '''
        },
        'routine_quotidienne': {
            'title': 'Routines Quotidiennes - EcoBites',
            'description': 'Routines de durabilité depuis votre application',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?routine ?nom ?duree ?frequence ?jour ?associe
                WHERE {
                    ?routine rdf:type ecobite:RoutineQuotidienne .
                    OPTIONAL { ?routine rdfs:label ?nom . }
                    OPTIONAL { ?routine ecobite:duréeExerciceQuotidien ?duree . }
                    OPTIONAL { ?routine ecobite:fréquence ?frequence . }
                    OPTIONAL { ?routine ecobite:jourSemaine ?jour . }
                    OPTIONAL { ?routine ecobite:associéÀ ?associe . }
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
        },
        'activites_exercices': {
            'title': 'Activités et Exercices - Complet',
            'description': 'Toutes les activités physiques avec détails complets',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?exercice ?nom ?type ?duree ?intensite ?calories ?individuNom
                WHERE {
                    ?exercice rdf:type ?typeClass .
                    ?typeClass rdfs:subClassOf* ecobite:TypeExercice .
                    OPTIONAL { ?exercice rdfs:label ?nom . }
                    OPTIONAL { ?exercice ecobite:typeExercice ?type . }
                    OPTIONAL { ?exercice ecobite:duréeExercice ?duree . }
                    OPTIONAL { ?exercice ecobite:intensitéExercice ?intensite . }
                    OPTIONAL { ?exercice ecobite:caloriesBrûlées ?calories . }
                    OPTIONAL {
                        ?exercice ecobite:effectuéPar ?individu .
                        ?individu rdfs:label ?individuNom .
                    }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'scores_bien_etre': {
            'title': 'Scores de Bien-être - Analyse Complète',
            'description': 'Scores physiques et nutritionnels de tous les utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?score ?individuNom ?scorePhysique ?scoreNutritionnel ?scoreTotal
                WHERE {
                    ?score rdf:type ecobite:ScoreBienÊtre .
                    OPTIONAL { ?score ecobite:appartientÀ ?individu . }
                    OPTIONAL { ?individu rdfs:label ?individuNom . }
                    OPTIONAL { ?score ecobite:scorePhysique ?scorePhysique . }
                    OPTIONAL { ?score ecobite:scoreNutritionnel ?scoreNutritionnel . }
                    OPTIONAL { ?score ecobite:scoreTotal ?scoreTotal . }
                }
                ORDER BY DESC(?scoreTotal)
            '''
        },
        'plans_exercices': {
            'title': 'Plans d\'Exercices - Catalogue Complet',
            'description': 'Tous les plans d\'exercices avec niveaux et durées',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?plan ?nom ?description ?duree ?niveau
                WHERE {
                    ?plan rdf:type ecobite:PlanExercice .
                    OPTIONAL { ?plan rdfs:label ?nom . }
                    OPTIONAL { ?plan ecobite:description ?description . }
                    OPTIONAL { ?plan ecobite:duréeSemaine ?duree . }
                    OPTIONAL { ?plan ecobite:niveauPhysiqueRecommandé ?niveau . }
                }
                ORDER BY ?niveau ?nom
            '''
        },
        'plans_nutritionnels': {
            'title': 'Plans Nutritionnels - Base Complète',
            'description': 'Tous les plans nutritionnels avec objectifs et calories',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?plan ?nom ?objectif ?calories ?description
                WHERE {
                    ?plan rdf:type ecobite:PlanNutritionnel .
                    OPTIONAL { ?plan rdfs:label ?nom . }
                    OPTIONAL { ?plan ecobite:objectif ?objectif . }
                    OPTIONAL { ?plan ecobite:apportCaloriqueJournalier ?calories . }
                    OPTIONAL { ?plan ecobite:description ?description . }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'plans_durables': {
            'title': 'Plans Durables - Impact Environnemental',
            'description': 'Plans de durabilité avec réduction d\'empreinte carbone',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?plan ?nom ?reduction ?description
                WHERE {
                    ?plan rdf:type ecobite:PlanDurable .
                    OPTIONAL { ?plan rdfs:label ?nom . }
                    OPTIONAL { ?plan ecobite:réductionEmpreinte ?reduction . }
                    OPTIONAL { ?plan ecobite:description ?description . }
                }
                ORDER BY DESC(?reduction)
            '''
        },
        'regimes_alimentaires': {
            'title': 'Régimes Alimentaires - Types et Aliments',
            'description': 'Tous les régimes avec aliments recommandés',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?regime ?nom ?type ?description ?alimentNom
                WHERE {
                    ?regime rdf:type ecobite:RegimeAlimentaire .
                    OPTIONAL { ?regime rdfs:label ?nom . }
                    OPTIONAL { ?regime ecobite:typeRegime ?type . }
                    OPTIONAL { ?regime ecobite:description ?description . }
                    OPTIONAL {
                        ?regime ecobite:recommande ?aliment .
                        ?aliment rdfs:label ?alimentNom .
                    }
                }
                ORDER BY ?type ?nom
            '''
        },
        'nutriments_essentiels': {
            'title': 'Nutriments Essentiels - Classification',
            'description': 'Base de données des nutriments par type',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?nutriment ?nom ?type ?description
                WHERE {
                    ?nutriment rdf:type ecobite:NutrimentEssentiel .
                    OPTIONAL { ?nutriment rdfs:label ?nom . }
                    OPTIONAL { ?nutriment ecobite:typeNutriment ?type . }
                    OPTIONAL { ?nutriment ecobite:description ?description . }
                }
                ORDER BY ?type ?nom
            '''
        },
        'empreintes_carbone': {
            'title': 'Empreintes Carbone - Impact Alimentaire',
            'description': 'Empreinte carbone de tous les aliments',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?empreinte ?alimentNom ?valeur ?description
                WHERE {
                    ?empreinte rdf:type ecobite:EmpreinteCarbone .
                    OPTIONAL { ?empreinte ecobite:concerne ?aliment . }
                    OPTIONAL { ?aliment rdfs:label ?alimentNom . }
                    OPTIONAL { ?empreinte ecobite:valeur ?valeur . }
                    OPTIONAL { ?empreinte ecobite:description ?description . }
                }
                ORDER BY DESC(?valeur)
            '''
        },
        'saisonnalites': {
            'title': 'Saisonnalités - Calendrier Alimentaire',
            'description': 'Disponibilité saisonnière des aliments',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?saisonnalite ?alimentNom ?saison ?moisDebut ?moisFin
                WHERE {
                    ?saisonnalite rdf:type ecobite:Saisonnalité .
                    OPTIONAL { ?saisonnalite ecobite:concerne ?aliment . }
                    OPTIONAL { ?aliment rdfs:label ?alimentNom . }
                    OPTIONAL { ?saisonnalite ecobite:saison ?saison . }
                    OPTIONAL { ?saisonnalite ecobite:moisDébut ?moisDebut . }
                    OPTIONAL { ?saisonnalite ecobite:moisFin ?moisFin . }
                }
                ORDER BY ?saison ?alimentNom
            '''
        },
        'equilibres_nutritifs': {
            'title': 'Équilibres Nutritifs - Apports Recommandés',
            'description': 'Équilibres nutritionnels personnalisés',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?equilibre ?individuNom ?apportEnergetique ?apportQuotidien ?microNutriments
                WHERE {
                    ?equilibre rdf:type ecobite:ÉquilibreNutritif .
                    OPTIONAL { ?equilibre ecobite:appartientÀ ?individu . }
                    OPTIONAL { ?individu rdfs:label ?individuNom . }
                    OPTIONAL { ?equilibre ecobite:apportÉnergétique ?apportEnergetique . }
                    OPTIONAL { ?equilibre ecobite:apportQuotidienRecommandé ?apportQuotidien . }
                    OPTIONAL { ?equilibre ecobite:apportMicroNutriments ?microNutriments . }
                }
                ORDER BY ?individuNom
            '''
        },
        'crud_recommandations_create': {
            'title': 'CREATE - Nouvelles Recommandations Personnalisées',
            'description': 'Créer des recommandations intelligentes basées sur les profils utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                # Analyse pour créer de nouvelles recommandations
                SELECT ?individu ?nom ?imc ?age ?scorePhysique ?scoreNutritionnel ?recommandationSuggérée
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?nom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    
                    # Calcul IMC pour recommandations
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Récupérer scores existants
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scorePhysique ?scorePhysique .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    # Logique de recommandation basée sur IMC
                    BIND(
                        IF(?imc < 18.5, "Régime Équilibré + Exercice Modéré",
                        IF(?imc < 25, "Maintien + Exercice Régulier", 
                        IF(?imc < 30, "Régime Hyperprotéiné + Exercice Intense",
                        "Plan Durabilité + Exercice Adapté"))) AS ?recommandationSuggérée
                    )
                    
                    # Filtrer ceux sans recommandation existante
                    FILTER NOT EXISTS {
                        ?recoExistante rdf:type ecobite:RecommandationHybride .
                        ?recoExistante ecobite:recommandéPour ?individu .
                    }
                }
                ORDER BY DESC(?imc)
            '''
        },
        'crud_recommandations_read': {
            'title': 'READ - Recommandations Existantes par Priorité',
            'description': 'Lire toutes les recommandations triées par priorité et statut',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?recommandation ?individuNom ?priorité ?statut ?planExercice ?planNutritionnel ?planDurable ?dateCreation
                WHERE {
                    ?recommandation rdf:type ecobite:RecommandationHybride .
                    ?recommandation ecobite:recommandéPour ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?recommandation ecobite:priorité ?priorité .
                    
                    # Statut de la recommandation
                    OPTIONAL { ?recommandation ecobite:statut ?statut . }
                    BIND(IF(BOUND(?statut), ?statut, "En attente") AS ?statut)
                    
                    # Plans associés
                    OPTIONAL {
                        ?recommandation ecobite:inclutPlanExercice ?planExerciceURI .
                        ?planExerciceURI rdfs:label ?planExercice .
                    }
                    OPTIONAL {
                        ?recommandation ecobite:inclutPlanNutritionnel ?planNutritionnelURI .
                        ?planNutritionnelURI rdfs:label ?planNutritionnel .
                    }
                    OPTIONAL {
                        ?recommandation ecobite:inclutPlanDurable ?planDurableURI .
                        ?planDurableURI rdfs:label ?planDurable .
                    }
                    
                    OPTIONAL { ?recommandation ecobite:dateCreation ?dateCreation . }
                }
                ORDER BY DESC(?priorité) ?statut ?individuNom
            '''
        },
        'crud_recommandations_update': {
            'title': 'UPDATE - Mise à Jour Statut Recommandations',
            'description': 'Suivre l\'évolution et mise à jour des recommandations appliquées',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?recommandation ?individuNom ?statutActuel ?prioritéActuelle ?progressionScore ?actionRequise
                WHERE {
                    ?recommandation rdf:type ecobite:RecommandationHybride .
                    ?recommandation ecobite:recommandéPour ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?recommandation ecobite:priorité ?prioritéActuelle .
                    
                    # Statut actuel
                    OPTIONAL { ?recommandation ecobite:statut ?statutActuel . }
                    BIND(IF(BOUND(?statutActuel), ?statutActuel, "En attente") AS ?statutActuel)
                    
                    # Progression basée sur les scores
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreTotal ?scoreTotal .
                        
                        # Évaluer la progression
                        BIND(
                            IF(?scoreTotal >= 80, "Excellent - Recommandation réussie",
                            IF(?scoreTotal >= 60, "Bon - En progression",
                            IF(?scoreTotal >= 40, "Moyen - Ajustements nécessaires",
                            "Faible - Révision complète requise"))) AS ?progressionScore
                        )
                        
                        # Action recommandée
                        BIND(
                            IF(?scoreTotal >= 80, "Marquer comme 'Terminé'",
                            IF(?scoreTotal >= 60, "Continuer le suivi",
                            IF(?scoreTotal >= 40, "Ajuster les paramètres",
                            "Créer nouvelle recommandation"))) AS ?actionRequise
                        )
                    }
                    
                    # Filtrer les recommandations actives
                    FILTER(?statutActuel != "Terminé" && ?statutActuel != "Obsolète")
                }
                ORDER BY DESC(?prioritéActuelle) ?statutActuel
            '''
        },
        'crud_recommandations_delete': {
            'title': 'DELETE - Recommandations Obsolètes à Supprimer',
            'description': 'Identifier les recommandations obsolètes ou terminées à nettoyer',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?recommandation ?individuNom ?statut ?priorité ?raisonSuppression ?scoreActuel
                WHERE {
                    ?recommandation rdf:type ecobite:RecommandationHybride .
                    ?recommandation ecobite:recommandéPour ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?recommandation ecobite:priorité ?priorité .
                    
                    OPTIONAL { ?recommandation ecobite:statut ?statut . }
                    BIND(IF(BOUND(?statut), ?statut, "En attente") AS ?statut)
                    
                    # Score actuel pour évaluation
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreTotal ?scoreActuel .
                    }
                    
                    # Critères de suppression
                    BIND(
                        IF(?statut = "Terminé", "Recommandation réussie - Archivage",
                        IF(?statut = "Obsolète", "Marquée obsolète - Suppression",
                        IF(?scoreActuel >= 85, "Objectif atteint - Archivage",
                        IF(?priorité <= 2, "Priorité faible - Nettoyage",
                        "À conserver")))) AS ?raisonSuppression
                    )
                    
                    # Filtrer seulement celles à supprimer
                    FILTER(?raisonSuppression != "À conserver")
                }
                ORDER BY ?raisonSuppression DESC(?scoreActuel)
            '''
        },
        'crud_equilibre_create': {
            'title': 'CREATE - Nouveaux Équilibres Nutritifs Personnalisés',
            'description': 'Définir des ratios nutritionnels personnalisés (protéines, glucides, lipides)',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?imc ?age ?sexe ?ratioProtéinesSuggéré ?ratioGlucidesSuggéré ?ratioLipidesSuggéré ?caloriesSuggérées
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?nom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:sexe ?sexe .
                    
                    # Calcul IMC
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Ratios personnalisés basés sur profil
                    BIND(
                        IF(?imc < 18.5, "25%",  # Maigreur - plus de protéines
                        IF(?imc < 25, "20%",    # Normal - équilibré
                        IF(?imc < 30, "30%",    # Surpoids - hyperprotéiné
                        "35%"))) AS ?ratioProtéinesSuggéré  # Obésité - très hyperprotéiné
                    )
                    
                    BIND(
                        IF(?imc < 18.5, "55%",  # Maigreur - plus de glucides
                        IF(?imc < 25, "50%",    # Normal - équilibré
                        IF(?imc < 30, "40%",    # Surpoids - moins de glucides
                        "35%"))) AS ?ratioGlucidesSuggéré   # Obésité - glucides réduits
                    )
                    
                    BIND(
                        IF(?imc < 18.5, "20%",  # Maigreur - lipides normaux
                        IF(?imc < 25, "30%",    # Normal - équilibré
                        IF(?imc < 30, "30%",    # Surpoids - lipides contrôlés
                        "30%"))) AS ?ratioLipidesSuggéré    # Obésité - lipides contrôlés
                    )
                    
                    # Calories suggérées basées sur sexe, âge, IMC
                    BIND(
                        IF(?sexe = "homme",
                            IF(?age < 30, 2500, IF(?age < 50, 2300, 2100)),
                            IF(?age < 30, 2000, IF(?age < 50, 1800, 1600))
                        ) * 
                        IF(?imc < 18.5, 1.2,   # Maigreur - augmenter
                        IF(?imc < 25, 1.0,     # Normal - maintenir
                        IF(?imc < 30, 0.8,     # Surpoids - réduire
                        0.7)))                 # Obésité - réduire davantage
                        AS ?caloriesSuggérées
                    )
                    
                    # Filtrer ceux sans équilibre nutritif existant
                    FILTER NOT EXISTS {
                        ?equilibreExistant rdf:type ecobite:ÉquilibreNutritif .
                        ?equilibreExistant ecobite:appartientÀ ?individu .
                    }
                }
                ORDER BY DESC(?imc)
            '''
        },
        'crud_equilibre_read': {
            'title': 'READ - Équilibres Nutritifs Actuels',
            'description': 'Lire les paramètres nutritionnels personnalisés existants',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?equilibre ?individuNom ?apportEnergetique ?ratioProtéines ?ratioGlucides ?ratioLipides ?apportQuotidien ?microNutriments ?efficacité
                WHERE {
                    ?equilibre rdf:type ecobite:ÉquilibreNutritif .
                    ?equilibre ecobite:appartientÀ ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?equilibre ecobite:apportÉnergétique ?apportEnergetique .
                    
                    # Ratios nutritionnels (si disponibles)
                    OPTIONAL { ?equilibre ecobite:ratioProtéines ?ratioProtéines . }
                    OPTIONAL { ?equilibre ecobite:ratioGlucides ?ratioGlucides . }
                    OPTIONAL { ?equilibre ecobite:ratioLipides ?ratioLipides . }
                    
                    ?equilibre ecobite:apportQuotidienRecommandé ?apportQuotidien .
                    ?equilibre ecobite:apportMicroNutriments ?microNutriments .
                    
                    # Évaluer l'efficacité basée sur le score de bien-être
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                        
                        BIND(
                            IF(?scoreNutritionnel >= 80, "Excellent",
                            IF(?scoreNutritionnel >= 60, "Bon",
                            IF(?scoreNutritionnel >= 40, "Moyen",
                            "À améliorer"))) AS ?efficacité
                        )
                    }
                    
                    BIND(IF(BOUND(?efficacité), ?efficacité, "Non évalué") AS ?efficacité)
                }
                ORDER BY ?efficacité DESC(?apportEnergetique)
            '''
        },
        'crud_equilibre_update': {
            'title': 'UPDATE - Ajustement Équilibres selon Évolution',
            'description': 'Ajuster les paramètres nutritionnels selon l\'évolution des utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?equilibre ?individuNom ?imcActuel ?scoreNutritionnel ?apportActuel ?ajustementSuggéré ?nouveauRatioProtéines ?nouveauRatioGlucides
                WHERE {
                    ?equilibre rdf:type ecobite:ÉquilibreNutritif .
                    ?equilibre ecobite:appartientÀ ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?equilibre ecobite:apportÉnergétique ?apportActuel .
                    
                    # Données actuelles de l'individu
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
                    
                    # Score nutritionnel actuel
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    # Logique d'ajustement basée sur IMC et score
                    BIND(
                        IF(?scoreNutritionnel < 40, "Révision complète nécessaire",
                        IF(?scoreNutritionnel < 60, "Ajustements mineurs requis",
                        IF(?imcActuel < 18.5, "Augmenter apport calorique",
                        IF(?imcActuel > 25, "Réduire apport calorique",
                        "Maintenir équilibre actuel")))) AS ?ajustementSuggéré
                    )
                    
                    # Nouveaux ratios suggérés
                    BIND(
                        IF(?scoreNutritionnel < 40, "35%",
                        IF(?imcActuel < 18.5, "25%",
                        IF(?imcActuel > 25, "30%", "20%"))) AS ?nouveauRatioProtéines
                    )
                    
                    BIND(
                        IF(?scoreNutritionnel < 40, "35%",
                        IF(?imcActuel < 18.5, "55%",
                        IF(?imcActuel > 25, "40%", "50%"))) AS ?nouveauRatioGlucides
                    )
                    
                    # Filtrer seulement ceux nécessitant des ajustements
                    FILTER(?ajustementSuggéré != "Maintenir équilibre actuel")
                }
                ORDER BY ?ajustementSuggéré DESC(?scoreNutritionnel)
            '''
        },
        'crud_plans_nutritionnels_integration': {
            'title': 'INTEGRATION - Plans Nutritionnels avec Recommandations',
            'description': 'Intégration complète Plans Nutritionnels ↔ Recommandations ↔ Équilibres',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?individuNom ?planNutritionnel ?objectifPlan ?caloriesPlan ?equilibrePersonnalisé ?apportEquilibre ?recommandation ?priorité ?compatibilité
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    
                    # Plan nutritionnel associé
                    OPTIONAL {
                        ?recommandation rdf:type ecobite:RecommandationHybride .
                        ?recommandation ecobite:recommandéPour ?individu .
                        ?recommandation ecobite:priorité ?priorité .
                        ?recommandation ecobite:inclutPlanNutritionnel ?planNutritionnelURI .
                        ?planNutritionnelURI rdfs:label ?planNutritionnel .
                        ?planNutritionnelURI ecobite:objectif ?objectifPlan .
                        ?planNutritionnelURI ecobite:apportCaloriqueJournalier ?caloriesPlan .
                    }
                    
                    # Équilibre nutritif personnalisé
                    OPTIONAL {
                        ?equilibreURI rdf:type ecobite:ÉquilibreNutritif .
                        ?equilibreURI ecobite:appartientÀ ?individu .
                        ?equilibreURI ecobite:apportÉnergétique ?apportEquilibre .
                        BIND("Personnalisé" AS ?equilibrePersonnalisé)
                    }
                    
                    # Évaluer la compatibilité
                    BIND(
                        IF(BOUND(?caloriesPlan) && BOUND(?apportEquilibre),
                            IF(ABS(?caloriesPlan - ?apportEquilibre) <= 200, "Compatible",
                            IF(ABS(?caloriesPlan - ?apportEquilibre) <= 400, "Ajustement mineur",
                            "Incompatible - Révision requise")),
                        IF(BOUND(?caloriesPlan), "Plan seul",
                        IF(BOUND(?apportEquilibre), "Équilibre seul", "Aucun paramètre"))) AS ?compatibilité
                    )
                }
                ORDER BY ?compatibilité DESC(?priorité) ?individuNom
            '''
        },
        'crud_activite_create': {
            'title': 'CREATE - Nouvelle Session d\'Exercice',
            'description': 'Enregistrer une nouvelle session d\'exercice avec métadonnées',
            'query': '''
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
            '''
        },
        'crud_activite_read': {
            'title': 'READ - Sessions d\'Exercice par Utilisateur',
            'description': 'Lire toutes les sessions d\'exercice avec détails complets',
            'query': '''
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
            '''
        },
        'crud_activite_update': {
            'title': 'UPDATE - Mise à Jour Session d\'Exercice',
            'description': 'Mettre à jour les informations d\'une session si nécessaire',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?activite ?individuNom ?typeExercice ?dureeActuelle ?nouvelleCalories ?ajustementSuggere
                WHERE {
                    ?activite rdf:type ecobite:ActiviteExercice .
                    ?activite ecobite:effectuéPar ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:poids ?poids .
                    ?activite ecobite:utilise ?exerciceType .
                    ?exerciceType rdfs:label ?typeExercice .
                    ?activite ecobite:duréeExercice ?dureeActuelle .
                    ?activite ecobite:caloriesBrûlées ?caloriesActuelles .
                    
                    # Recalcul des calories basé sur nouveau poids
                    BIND(?poids * ?dureeActuelle * 0.1 AS ?nouvelleCalories)
                    
                    BIND(
                        IF(ABS(?nouvelleCalories - ?caloriesActuelles) > 50, "Mise à jour requise",
                        "Valeurs correctes") AS ?ajustementSuggere
                    )
                    
                    FILTER(?ajustementSuggere = "Mise à jour requise")
                }
                ORDER BY DESC(?nouvelleCalories)
            '''
        },
        'crud_activite_delete': {
            'title': 'DELETE - Sessions Erronées à Supprimer',
            'description': 'Identifier et supprimer les entrées erronées',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?activite ?individuNom ?typeExercice ?duree ?calories ?raisonSuppression ?actionRecommandee
                WHERE {
                    ?activite rdf:type ecobite:ActiviteExercice .
                    ?activite ecobite:effectuéPar ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?activite ecobite:utilise ?exerciceType .
                    ?exerciceType rdfs:label ?typeExercice .
                    ?activite ecobite:duréeExercice ?duree .
                    ?activite ecobite:caloriesBrûlées ?calories .
                    
                    # Critères de suppression plus réalistes
                    BIND(
                        IF(?duree <= 0, "Durée invalide (≤0)",
                        IF(?calories <= 0, "Calories invalides (≤0)",
                        IF(?duree > 480, "Durée excessive (>8h)",
                        IF(?calories > 3000, "Calories excessives (>3000)",
                        IF(?duree < 1, "Durée trop courte (<1min)",
                        IF(?calories / ?duree > 100, "Ratio calories/minute suspect",
                        "Valide")))))) AS ?raisonSuppression
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?raisonSuppression = "Durée invalide (≤0)" || ?raisonSuppression = "Calories invalides (≤0)", 
                            "Supprimer - Données invalides",
                        IF(?raisonSuppression = "Durée trop courte (<1min)", 
                            "Supprimer - Session non significative",
                        IF(?raisonSuppression != "Valide", 
                            "Vérifier et corriger les valeurs",
                        "Conserver"))) AS ?actionRecommandee
                    )
                    
                    FILTER(?raisonSuppression != "Valide")
                }
                ORDER BY ?raisonSuppression DESC(?calories)
            '''
        },
        'crud_type_exercice_create': {
            'title': 'CREATE - Nouveau Type d\'Exercice',
            'description': 'Analyser les besoins pour créer de nouveaux types d\'exercices',
            'query': '''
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
            '''
        },
        'crud_type_exercice_read': {
            'title': 'READ - Catalogue Complet des Types d\'Exercices',
            'description': 'Lire la liste complète des types d\'exercices disponibles',
            'query': '''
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
            '''
        },
        'crud_type_exercice_update': {
            'title': 'UPDATE - Mise à Jour Métadonnées Types d\'Exercices',
            'description': 'Mettre à jour les informations des types d\'exercices',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?typeExercice ?nom ?categorie ?utilisationsRecentes ?tendance ?actionSuggeree
                WHERE {
                    ?typeExercice rdf:type ecobite:TypeExercice .
                    ?typeExercice rdfs:label ?nom .
                    ?typeExercice ecobite:typeExercice ?categorie .
                    
                    # Analyser les utilisations récentes
                    {
                        SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsRecentes) WHERE {
                            ?activite rdf:type ecobite:ActiviteExercice .
                            ?activite ecobite:utilise ?typeExercice .
                        }
                        GROUP BY ?typeExercice
                    }
                    
                    # Analyser la tendance
                    BIND(
                        IF(?utilisationsRecentes >= 30, "En hausse",
                        IF(?utilisationsRecentes >= 10, "Stable",
                        IF(?utilisationsRecentes >= 1, "En baisse", "Inutilisé"))) AS ?tendance
                    )
                    
                    # Suggestions d'actions
                    BIND(
                        IF(?tendance = "En hausse", "Promouvoir davantage",
                        IF(?tendance = "Stable", "Maintenir",
                        IF(?tendance = "En baisse", "Relancer avec promotions",
                        "Considérer suppression"))) AS ?actionSuggeree
                    )
                    
                    # Filtrer seulement ceux nécessitant des actions
                    FILTER(?actionSuggeree != "Maintenir")
                }
                ORDER BY ?tendance DESC(?utilisationsRecentes)
            '''
        },
        'crud_type_exercice_delete': {
            'title': 'DELETE - Types d\'Exercices Obsolètes',
            'description': 'Identifier les types d\'exercices obsolètes à supprimer',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?typeExercice ?nom ?categorie ?utilisationsTotal ?raisonSuppression ?actionRecommandee
                WHERE {
                    ?typeExercice rdf:type ecobite:TypeExercice .
                    ?typeExercice rdfs:label ?nom .
                    ?typeExercice ecobite:typeExercice ?categorie .
                    
                    # Compter les utilisations totales
                    OPTIONAL {
                        SELECT ?typeExercice (COUNT(?activite) AS ?utilisationsTotal) WHERE {
                            ?activite rdf:type ecobite:ActiviteExercice .
                            ?activite ecobite:utilise ?typeExercice .
                        }
                        GROUP BY ?typeExercice
                    }
                    
                    BIND(IF(BOUND(?utilisationsTotal), ?utilisationsTotal, 0) AS ?utilisationsTotal)
                    
                    # Critères de suppression plus nuancés
                    BIND(
                        IF(?utilisationsTotal = 0, "Jamais utilisé",
                        IF(?utilisationsTotal = 1, "Une seule utilisation",
                        IF(?utilisationsTotal < 3, "Très peu utilisé (< 3)",
                        IF(CONTAINS(?nom, "test") || CONTAINS(?nom, "temp"), "Type de test",
                        IF(STRLEN(?nom) < 3, "Nom trop court",
                        "À conserver"))))) AS ?raisonSuppression
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?raisonSuppression = "Type de test", "Supprimer - Données temporaires",
                        IF(?raisonSuppression = "Nom trop court", "Corriger le nom ou supprimer",
                        IF(?raisonSuppression = "Jamais utilisé", "Supprimer si pas prévu d'usage",
                        IF(?raisonSuppression != "À conserver", "Évaluer utilité future",
                        "Conserver")))) AS ?actionRecommandee
                    )
                    
                    # Filtrer seulement ceux à évaluer
                    FILTER(?raisonSuppression != "À conserver")
                }
                ORDER BY ?utilisationsTotal ?raisonSuppression
            '''
        },
        'activite_statistiques': {
            'title': 'STATISTIQUES - Activité Physique Complètes',
            'description': 'Vue d\'ensemble complète du module activité physique',
            'query': '''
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
            '''
        },
        'crud_aliment_create': {
            'title': 'CREATE - Nouvel Aliment avec Valeurs Nutritionnelles',
            'description': 'Suggestions d\'aliments à ajouter avec valeurs nutritionnelles',
            'query': '''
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
            '''
        },
        'crud_aliment_read': {
            'title': 'READ - Base des Aliments avec Recherche Multi-Critères',
            'description': 'Lire et rechercher des aliments selon différents critères',
            'query': '''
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
            '''
        },
        'crud_aliment_update': {
            'title': 'UPDATE - Mise à Jour Valeurs Nutritionnelles',
            'description': 'Détecter et corriger les valeurs nutritionnelles problématiques',
            'query': '''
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
            '''
        },
        'crud_aliment_delete': {
            'title': 'DELETE - Aliments Obsolètes ou Erronés',
            'description': 'Identifier les aliments à supprimer de la base',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?aliment ?nom ?calories ?raisonSuppression ?recommandationAction
                WHERE {
                    ?aliment rdf:type ecobite:Aliment .
                    ?aliment rdfs:label ?nom .
                    
                    # Utiliser les vraies propriétés RDF
                    OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
                    OPTIONAL { ?aliment ecobite:protéines ?proteines . }
                    OPTIONAL { ?aliment ecobite:glucides ?glucides . }
                    OPTIONAL { ?aliment ecobite:lipides ?lipides . }
                    
                    # Critères de suppression basés sur les données réelles
                    BIND(
                        IF(!BOUND(?calories), "Aucune donnée calorique",
                        IF(?calories <= 0, "Calories invalides (≤0)",
                        IF(?calories > 2000, "Calories excessives (>2000)",
                        IF(BOUND(?proteines) && ?proteines < 0, "Protéines négatives",
                        IF(BOUND(?glucides) && ?glucides < 0, "Glucides négatifs",
                        IF(BOUND(?lipides) && ?lipides < 0, "Lipides négatifs",
                        IF(STRLEN(?nom) < 2, "Nom trop court",
                        IF(CONTAINS(?nom, "test") || CONTAINS(?nom, "temp"), "Données de test",
                        "À conserver")))))))) AS ?raisonSuppression
                    )
                    
                    # Recommandation d'action
                    BIND(
                        IF(?raisonSuppression = "Aucune donnée calorique", "Compléter les données ou supprimer",
                        IF(?raisonSuppression = "Données de test", "Supprimer - Données temporaires",
                        IF(?raisonSuppression = "Nom trop court", "Corriger le nom ou supprimer",
                        IF(?raisonSuppression != "À conserver", "Corriger les valeurs ou supprimer",
                        "Conserver")))) AS ?recommandationAction
                    )
                    
                    # Filtrer seulement ceux à traiter
                    FILTER(?raisonSuppression != "À conserver")
                }
                ORDER BY ?raisonSuppression DESC(?calories)
            '''
        },
        'crud_regime_create': {
            'title': 'CREATE - Nouveau Régime Alimentaire Personnalisé',
            'description': 'Créer des régimes adaptés aux profils utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?nom ?imc ?age ?regimeSuggere ?alimentsRecommandes ?objectifNutritionnel
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?nom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    
                    # Calcul IMC
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Suggestion de régime basée sur IMC et âge
                    BIND(
                        IF(?imc < 18.5, "RégimeÉquilibré",
                        IF(?imc < 25, 
                            IF(?age < 30, "RégimeSportif", "RégimeÉquilibré"),
                        IF(?imc < 30, "RégimeHyperprotéiné",
                        "RégimeFaibleEnGlucides"))) AS ?regimeSuggere
                    )
                    
                    # Recommandations d'aliments selon le régime
                    BIND(
                        IF(?regimeSuggere = "RégimeÉquilibré", "Fruits, légumes, céréales complètes",
                        IF(?regimeSuggere = "RégimeSportif", "Protéines, glucides complexes, fruits",
                        IF(?regimeSuggere = "RégimeHyperprotéiné", "Viandes maigres, poissons, légumineuses",
                        "Légumes verts, protéines, lipides sains"))) AS ?alimentsRecommandes
                    )
                    
                    # Objectif nutritionnel
                    BIND(
                        IF(?imc < 18.5, "Prise de poids saine",
                        IF(?imc < 25, "Maintien et performance",
                        IF(?imc < 30, "Perte de poids contrôlée",
                        "Réduction significative"))) AS ?objectifNutritionnel
                    )
                    
                    # Filtrer ceux sans régime existant
                    FILTER NOT EXISTS {
                        ?regimeExistant rdf:type ?typeRegime .
                        ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                        ?regimeExistant ecobite:suiviPar ?individu .
                    }
                }
                ORDER BY DESC(?imc) ?age
            '''
        },
        'crud_regime_read': {
            'title': 'READ - Régimes et Préférences Alimentaires',
            'description': 'Analyse des régimes recommandés selon profils utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?imc ?age ?regimeRecommande ?typeRegime ?efficacitePrevisionnelle ?prioriteAssignation
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:sexe ?sexe .
                    
                    # Calcul IMC
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Recommandation de régime selon profil
                    BIND(
                        IF(?imc < 18.5, "Régime Équilibré Enrichi",
                        IF(?imc < 25, 
                            IF(?age < 30, "Régime Sportif", "Régime Méditerranéen"),
                        IF(?imc < 30, "Régime Hyperprotéiné",
                        "Régime Faible en Glucides"))) AS ?regimeRecommande
                    )
                    
                    # Type de régime
                    BIND(
                        IF(?regimeRecommande = "Régime Équilibré Enrichi", "equilibre",
                        IF(?regimeRecommande = "Régime Sportif", "sportif",
                        IF(?regimeRecommande = "Régime Méditerranéen", "mediterraneen",
                        IF(?regimeRecommande = "Régime Hyperprotéiné", "hyperproteine",
                        "low_carb")))) AS ?typeRegime
                    )
                    
                    # Efficacité prévisionnelle
                    BIND(
                        IF(?imc > 30, "Très efficace - Perte rapide attendue",
                        IF(?imc > 25, "Efficace - Perte progressive",
                        IF(?imc < 18.5, "Efficace - Prise de poids saine",
                        "Maintien - Stabilisation"))) AS ?efficacitePrevisionnelle
                    )
                    
                    # Priorité d'assignation
                    BIND(
                        IF(?imc > 35, "Urgente - Obésité sévère",
                        IF(?imc > 30, "Haute - Obésité",
                        IF(?imc > 25, "Moyenne - Surpoids",
                        IF(?imc < 18.5, "Haute - Maigreur",
                        "Faible - Poids normal")))) AS ?prioriteAssignation
                    )
                }
                ORDER BY DESC(?imc) ?age
            '''
        },
        'crud_regime_update': {
            'title': 'UPDATE - Ajustement Régimes selon Évolution',
            'description': 'Suggestions d\'optimisation des régimes selon évolution utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?imcActuel ?scoreNutritionnel ?regimeActuelSuggere ?nouveauRegimeSuggere ?ajustementRequis ?raisonChangement
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    
                    # IMC actuel
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
                    
                    # Score nutritionnel actuel
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
                    
                    # Régime actuellement suggéré (baseline)
                    BIND(
                        IF(?imcActuel < 18.5, "Régime Équilibré",
                        IF(?imcActuel < 25, "Régime Méditerranéen",
                        IF(?imcActuel < 30, "Régime Hyperprotéiné",
                        "Régime Faible en Glucides"))) AS ?regimeActuelSuggere
                    )
                    
                    # Nouveau régime selon évolution du score
                    BIND(
                        IF(?scoreNutritionnel < 40, 
                            IF(?imcActuel > 25, "Régime Strict Hyperprotéiné", "Régime Équilibré Renforcé"),
                        IF(?scoreNutritionnel > 80,
                            IF(?age < 30, "Régime Sportif Performance", "Régime Méditerranéen Plus"),
                        ?regimeActuelSuggere)) AS ?nouveauRegimeSuggere
                    )
                    
                    # Déterminer si ajustement requis
                    BIND(
                        IF(?regimeActuelSuggere != ?nouveauRegimeSuggere, 
                            CONCAT("Changer vers ", ?nouveauRegimeSuggere),
                        IF(?scoreNutritionnel < 60, "Optimiser apports nutritionnels",
                        IF(?scoreNutritionnel > 80, "Maintenir et affiner",
                        "Régime adapté"))) AS ?ajustementRequis
                    )
                    
                    # Raison du changement
                    BIND(
                        IF(?scoreNutritionnel < 40, "Score nutritionnel faible - Régime plus strict",
                        IF(?scoreNutritionnel > 80, "Excellents résultats - Optimisation performance",
                        IF(?imcActuel > 30, "IMC élevé - Intensification nécessaire",
                        "Ajustement selon évolution"))) AS ?raisonChangement
                    )
                    
                    # Filtrer seulement ceux nécessitant des ajustements
                    FILTER(?ajustementRequis != "Régime adapté")
                }
                ORDER BY DESC(?imcActuel) ?scoreNutritionnel
            '''
        },
        'crud_regime_delete': {
            'title': 'DELETE - Régimes Obsolètes ou Inadaptés',
            'description': 'Identifier les régimes inadaptés nécessitant suppression ou révision',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?imcActuel ?scoreNutritionnel ?regimeActuel ?raisonSuppression ?actionRecommandee ?urgence
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:âge ?age .
                    
                    # IMC actuel
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
                    
                    # Score nutritionnel
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
                    
                    # Régime actuellement suggéré
                    BIND(
                        IF(?imcActuel < 18.5, "Régime Équilibré",
                        IF(?imcActuel < 25, "Régime Méditerranéen",
                        IF(?imcActuel < 30, "Régime Hyperprotéiné",
                        "Régime Faible en Glucides"))) AS ?regimeActuel
                    )
                    
                    # Critères de suppression/révision
                    BIND(
                        IF(?scoreNutritionnel < 25, "Score critique - Régime inefficace",
                        IF(?scoreNutritionnel < 35 && ?imcActuel > 30, "Obésité + Score faible - Régime inadapté",
                        IF(?scoreNutritionnel < 40 && ?imcActuel < 18.5, "Maigreur + Score faible - Régime dangereux",
                        IF(?imcActuel > 40, "Obésité morbide - Régime médical requis",
                        IF(?imcActuel < 16, "Maigreur extrême - Suivi médical requis",
                        "Régime approprié"))))) AS ?raisonSuppression
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?raisonSuppression = "Score critique - Régime inefficace", "Changer immédiatement de régime",
                        IF(?raisonSuppression = "Obésité morbide - Régime médical requis", "Consultation médicale urgente",
                        IF(?raisonSuppression = "Maigreur extrême - Suivi médical requis", "Suivi médical spécialisé",
                        IF(?raisonSuppression != "Régime approprié", "Révision et adaptation requises",
                        "Maintenir régime actuel")))) AS ?actionRecommandee
                    )
                    
                    # Niveau d'urgence
                    BIND(
                        IF(?imcActuel > 40 || ?imcActuel < 16, "URGENTE",
                        IF(?scoreNutritionnel < 25, "HAUTE",
                        IF(?scoreNutritionnel < 35, "MOYENNE",
                        "FAIBLE"))) AS ?urgence
                    )
                    
                    # Filtrer seulement ceux nécessitant une action
                    FILTER(?raisonSuppression != "Régime approprié")
                }
                ORDER BY ?urgence DESC(?imcActuel) ?scoreNutritionnel
            '''
        },
        'alimentation_statistiques': {
            'title': 'STATISTIQUES - Module Alimentation Complètes',
            'description': 'Vue d\'ensemble du module aliments et régimes',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?statistique ?valeur ?details
                WHERE {
                    {
                        # Total des aliments
                        SELECT ("Aliments disponibles" AS ?statistique) (COUNT(?aliment) AS ?valeur) ("Base alimentaire complète" AS ?details) WHERE {
                            ?aliment rdf:type ecobite:Aliment .
                        }
                    }
                    UNION
                    {
                        # Régimes actifs
                        SELECT ("Régimes actifs" AS ?statistique) (COUNT(?regime) AS ?valeur) ("Tous types confondus" AS ?details) WHERE {
                            ?regime rdf:type ?typeRegime .
                            ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                        }
                    }
                    UNION
                    {
                        # Utilisateurs avec régime
                        SELECT ("Utilisateurs avec régime" AS ?statistique) (COUNT(DISTINCT ?individu) AS ?valeur) ("Suivi nutritionnel" AS ?details) WHERE {
                            ?regime rdf:type ?typeRegime .
                            ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                            ?regime ecobite:suiviPar ?individu .
                        }
                    }
                    UNION
                    {
                        # Calories moyennes des aliments
                        SELECT ("Calories moyennes" AS ?statistique) (ROUND(AVG(?calories)) AS ?valeur) ("Par aliment dans la base" AS ?details) WHERE {
                            ?aliment rdf:type ecobite:Aliment .
                            ?aliment ecobite:calories ?calories .
                        }
                    }
                }
                ORDER BY ?statistique
            '''
        },
        
        # ========================================
        # DURABILITÉ + ROUTINE QUOTIDIENNE CRUD
        # ========================================
        
        'crud_empreinte_create': {
            'title': 'CREATE - Nouvelle Empreinte Carbone Aliment',
            'description': 'Enregistrer l\'empreinte carbone des choix alimentaires',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?aliment ?nomAliment ?categorieAliment ?empreinteEstimee ?scoreDurabilite ?prioriteAjout
                WHERE {
                    ?aliment rdf:type ecobite:Aliment .
                    ?aliment rdfs:label ?nomAliment .
                    
                    # Récupérer les calories pour estimation
                    OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
                    
                    # Catégoriser l'aliment pour estimer l'empreinte
                    BIND(
                        IF(CONTAINS(LCASE(?nomAliment), "viande") || CONTAINS(LCASE(?nomAliment), "bœuf") || CONTAINS(LCASE(?nomAliment), "porc"), "viande_rouge",
                        IF(CONTAINS(LCASE(?nomAliment), "poulet") || CONTAINS(LCASE(?nomAliment), "volaille"), "volaille",
                        IF(CONTAINS(LCASE(?nomAliment), "poisson") || CONTAINS(LCASE(?nomAliment), "saumon"), "poisson",
                        IF(CONTAINS(LCASE(?nomAliment), "fromage") || CONTAINS(LCASE(?nomAliment), "lait"), "produit_laitier",
                        IF(CONTAINS(LCASE(?nomAliment), "fruit") || CONTAINS(LCASE(?nomAliment), "pomme") || CONTAINS(LCASE(?nomAliment), "banane"), "fruit",
                        IF(CONTAINS(LCASE(?nomAliment), "légume") || CONTAINS(LCASE(?nomAliment), "carotte") || CONTAINS(LCASE(?nomAliment), "épinard"), "legume",
                        IF(CONTAINS(LCASE(?nomAliment), "céréale") || CONTAINS(LCASE(?nomAliment), "riz") || CONTAINS(LCASE(?nomAliment), "pain"), "cereale",
                        "autre"))))))) AS ?categorieAliment
                    )
                    
                    # Estimer l'empreinte carbone selon la catégorie (kg CO2/kg)
                    BIND(
                        IF(?categorieAliment = "viande_rouge", 27.0,
                        IF(?categorieAliment = "volaille", 6.9,
                        IF(?categorieAliment = "poisson", 4.2,
                        IF(?categorieAliment = "produit_laitier", 9.8,
                        IF(?categorieAliment = "fruit", 0.9,
                        IF(?categorieAliment = "legume", 0.4,
                        IF(?categorieAliment = "cereale", 2.5,
                        1.5))))))) AS ?empreinteEstimee
                    )
                    
                    # Calculer le score de durabilité (inversé)
                    BIND(
                        IF(?empreinteEstimee <= 1, 100,
                        IF(?empreinteEstimee <= 5, 80,
                        IF(?empreinteEstimee <= 15, 60,
                        IF(?empreinteEstimee <= 30, 40,
                        20)))) AS ?scoreDurabilite
                    )
                    
                    # Priorité d'ajout selon impact environnemental
                    BIND(
                        IF(?empreinteEstimee > 20, "Haute - Impact élevé à surveiller",
                        IF(?empreinteEstimee > 10, "Moyenne - Impact modéré",
                        IF(?empreinteEstimee > 5, "Faible - Impact acceptable",
                        "Très faible - Aliment durable"))) AS ?prioriteAjout
                    )
                    
                    # Filtrer ceux sans empreinte carbone existante
                    FILTER NOT EXISTS {
                        ?empreinteExistante rdf:type ecobite:EmpreinteCarbone .
                        ?empreinteExistante ecobite:aliment ?aliment .
                    }
                }
                ORDER BY DESC(?empreinteEstimee) ?nomAliment
            '''
        },
        
        'crud_empreinte_read': {
            'title': 'READ - Empreintes Carbone et Score Durabilité Global',
            'description': 'Lire et calculer le score de durabilité global des aliments',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?empreinte ?nomAliment ?empreinteCarbone ?scoreDurabilite ?categorieImpact ?recommandationUsage ?description
                WHERE {
                    ?empreinte rdf:type ecobite:EmpreinteCarbone .
                    ?empreinte rdfs:label ?nomAliment .
                    ?empreinte ecobite:valeur ?empreinteCarbone .
                    
                    OPTIONAL { ?empreinte ecobite:description ?description . }
                    
                    # Calculer le score de durabilité (inversé)
                    BIND(
                        IF(?empreinteCarbone <= 1, 100,
                        IF(?empreinteCarbone <= 5, 80,
                        IF(?empreinteCarbone <= 15, 60,
                        IF(?empreinteCarbone <= 30, 40,
                        20)))) AS ?scoreDurabilite
                    )
                    
                    # Catégoriser l'impact environnemental
                    BIND(
                        IF(?empreinteCarbone <= 1, "Très faible impact",
                        IF(?empreinteCarbone <= 5, "Faible impact",
                        IF(?empreinteCarbone <= 15, "Impact modéré",
                        IF(?empreinteCarbone <= 30, "Impact élevé",
                        "Impact très élevé")))) AS ?categorieImpact
                    )
                    
                    # Recommandation d'usage selon impact
                    BIND(
                        IF(?empreinteCarbone <= 1, "Consommation libre - Excellent choix écologique",
                        IF(?empreinteCarbone <= 5, "Consommation régulière recommandée",
                        IF(?empreinteCarbone <= 15, "Consommation modérée conseillée",
                        IF(?empreinteCarbone <= 30, "Consommation occasionnelle seulement",
                        "Limiter fortement - Chercher alternatives durables")))) AS ?recommandationUsage
                    )
                }
                ORDER BY DESC(?empreinteCarbone) ?nomAliment
            '''
        },
        
        'crud_empreinte_update': {
            'title': 'UPDATE - Mise à Jour Empreinte lors Nouveaux Achats',
            'description': 'Analyser les empreintes nécessitant mise à jour selon évolution',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?empreinte ?nomAliment ?empreinteActuelle ?nouvelleEmpreinteEstimee ?evolutionImpact ?actionRequise ?priorite
                WHERE {
                    ?empreinte rdf:type ecobite:EmpreinteCarbone .
                    ?empreinte rdfs:label ?nomAliment .
                    ?empreinte ecobite:valeur ?empreinteActuelle .
                    
                    # Simuler évolution selon tendances saisonnières et approvisionnement
                    BIND(
                        IF(CONTAINS(LCASE(?nomAliment), "local") || CONTAINS(LCASE(?nomAliment), "bio"), ?empreinteActuelle * 0.8,
                        IF(CONTAINS(LCASE(?nomAliment), "import") || CONTAINS(LCASE(?nomAliment), "exotique"), ?empreinteActuelle * 1.3,
                        IF(CONTAINS(LCASE(?nomAliment), "saison"), ?empreinteActuelle * 0.9,
                        IF(?empreinteActuelle > 20, ?empreinteActuelle * 1.15,
                        ?empreinteActuelle * 1.05)))) AS ?nouvelleEmpreinteEstimee
                    )
                    
                    # Calculer l'évolution de l'impact (%)
                    BIND((?nouvelleEmpreinteEstimee - ?empreinteActuelle) / ?empreinteActuelle * 100 AS ?evolutionImpact)
                    
                    # Déterminer l'action requise
                    BIND(
                        IF(?evolutionImpact > 25, "Mise à jour urgente - Impact fortement augmenté",
                        IF(?evolutionImpact > 15, "Mise à jour recommandée - Impact en hausse notable",
                        IF(?evolutionImpact < -15, "Mise à jour positive - Impact significativement réduit",
                        IF(?evolutionImpact < -5, "Mise à jour favorable - Impact réduit",
                        IF(ABS(?evolutionImpact) > 3, "Ajustement mineur nécessaire",
                        "Valeurs stables"))))) AS ?actionRequise
                    )
                    
                    # Priorité de mise à jour
                    BIND(
                        IF(?evolutionImpact > 25, "URGENTE",
                        IF(?evolutionImpact > 15, "HAUTE", 
                        IF(ABS(?evolutionImpact) > 10, "MOYENNE",
                        "FAIBLE"))) AS ?priorite
                    )
                    
                    # Filtrer seulement ceux nécessitant une action
                    FILTER(?actionRequise != "Valeurs stables")
                }
                ORDER BY DESC(?evolutionImpact) ?empreinteActuelle
            '''
        },
        
        'crud_routine_create': {
            'title': 'CREATE - Nouvelle Routine Quotidienne Durable',
            'description': 'Capturer les habitudes pour améliorer la durabilité',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individu ?individuNom ?routineSuggeree ?frequenceRecommandee ?impactEnvironnemental ?beneficeAttendus
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    
                    # Analyser le profil pour suggérer des routines durables
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
                    
                    # Suggérer des routines selon le profil
                    BIND(
                        IF(?age < 30, 
                            IF(?scoreNutritionnel > 70, "Routine Éco-Sportive Avancée", "Routine Éco-Débutant"),
                        IF(?age < 50,
                            IF(?scoreNutritionnel > 70, "Routine Familiale Durable", "Routine Équilibre Vie-Écologie"),
                        "Routine Senior Éco-responsable")) AS ?routineSuggeree
                    )
                    
                    # Fréquence recommandée
                    BIND(
                        IF(?routineSuggeree = "Routine Éco-Sportive Avancée", "Quotidienne",
                        IF(?routineSuggeree = "Routine Éco-Débutant", "3 fois par semaine",
                        IF(?routineSuggeree = "Routine Familiale Durable", "Quotidienne adaptée",
                        "Hebdomadaire progressive"))) AS ?frequenceRecommandee
                    )
                    
                    # Impact environnemental estimé
                    BIND(
                        IF(?routineSuggeree = "Routine Éco-Sportive Avancée", "Réduction 25-35% empreinte carbone",
                        IF(?routineSuggeree = "Routine Éco-Débutant", "Réduction 10-15% empreinte carbone",
                        IF(?routineSuggeree = "Routine Familiale Durable", "Réduction 20-30% empreinte carbone",
                        "Réduction 15-20% empreinte carbone"))) AS ?impactEnvironnemental
                    )
                    
                    # Bénéfices attendus
                    BIND(
                        CONCAT(
                            "Santé: Amélioration bien-être, ",
                            "Environnement: ", ?impactEnvironnemental, ", ",
                            "Économique: Réduction coûts alimentaires 15-25%"
                        ) AS ?beneficeAttendus
                    )
                    
                    # Filtrer ceux sans routine existante
                    FILTER NOT EXISTS {
                        ?routineExistante rdf:type ecobite:RoutineQuotidienne .
                        ?routineExistante ecobite:individu ?individu .
                    }
                }
                ORDER BY DESC(?scoreNutritionnel) ?age
            '''
        },
        
        'crud_routine_read': {
            'title': 'READ - Analyse Routines Durables Recommandées',
            'description': 'Analyser les routines durables recommandées selon profils utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?scoreNutritionnel ?routineRecommandee ?frequenceSuggeree ?dureeOptimale ?impactEnvironnemental ?coherenceEstimee
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    
                    # Score nutritionnel pour personnalisation
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
                    
                    # Recommander routine selon profil
                    BIND(
                        IF(?age < 25, 
                            IF(?scoreNutritionnel > 70, "Routine Éco-Sportive Intensive", "Routine Éco-Débutant Jeune"),
                        IF(?age < 35,
                            IF(?scoreNutritionnel > 70, "Routine Éco-Professionnelle", "Routine Équilibre Travail-Écologie"),
                        IF(?age < 50,
                            IF(?scoreNutritionnel > 70, "Routine Familiale Durable", "Routine Éco-Familiale Simple"),
                        "Routine Senior Éco-responsable"))) AS ?routineRecommandee
                    )
                    
                    # Fréquence suggérée selon routine
                    BIND(
                        IF(?routineRecommandee = "Routine Éco-Sportive Intensive", "quotidienne",
                        IF(?routineRecommandee = "Routine Éco-Professionnelle", "quotidienne",
                        IF(?routineRecommandee = "Routine Familiale Durable", "quotidienne",
                        IF(CONTAINS(?routineRecommandee, "Simple"), "hebdomadaire",
                        "3 fois par semaine")))) AS ?frequenceSuggeree
                    )
                    
                    # Durée optimale (minutes)
                    BIND(
                        IF(?routineRecommandee = "Routine Éco-Sportive Intensive", 45,
                        IF(?routineRecommandee = "Routine Éco-Professionnelle", 30,
                        IF(?routineRecommandee = "Routine Familiale Durable", 35,
                        IF(CONTAINS(?routineRecommandee, "Simple"), 60,
                        25)))) AS ?dureeOptimale
                    )
                    
                    # Impact environnemental estimé
                    BIND(
                        IF(?routineRecommandee = "Routine Éco-Sportive Intensive", "Réduction 30-40% empreinte carbone",
                        IF(?routineRecommandee = "Routine Éco-Professionnelle", "Réduction 25-35% empreinte carbone",
                        IF(?routineRecommandee = "Routine Familiale Durable", "Réduction 20-30% empreinte carbone",
                        IF(CONTAINS(?routineRecommandee, "Simple"), "Réduction 15-20% empreinte carbone",
                        "Réduction 10-15% empreinte carbone"))) AS ?impactEnvironnemental
                    )
                    
                    # Cohérence estimée selon profil
                    BIND(
                        IF(?scoreNutritionnel > 80, 90,
                        IF(?scoreNutritionnel > 60, 75,
                        IF(?scoreNutritionnel > 40, 60,
                        45))) AS ?coherenceEstimee
                    )
                }
                ORDER BY DESC(?coherenceEstimee) ?age
            '''
        },
        
        'crud_durabilite_lifestyle': {
            'title': 'INTEGRATION - Vision Complète Impact Écologique',
            'description': 'Intégrer DurabilitéLifestyle, EmpreinteCarbone et RoutineQuotidienne',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?scoreDurabiliteMoyen ?empreinteTotaleEstimee ?nombreRoutines ?niveauEngagement ?recommandationGlobale
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    
                    # Calculer le score de durabilité moyen des aliments consommés
                    OPTIONAL {
                        SELECT ?individu (AVG(?scoreDurabilite) AS ?scoreDurabiliteMoyen) WHERE {
                            ?regime rdf:type ?typeRegime .
                            ?typeRegime rdfs:subClassOf* ecobite:RégimeAlimentaire .
                            ?alimentation rdf:type ecobite:Alimentation .
                            ?alimentation ecobite:individu ?individu .
                            ?alimentation ecobite:regime ?regime .
                            ?regime ecobite:inclutAliment ?aliment .
                            ?empreinte rdf:type ecobite:EmpreinteCarbone .
                            ?empreinte ecobite:aliment ?aliment .
                            ?empreinte ecobite:valeur ?empreinteCarbone .
                            
                            BIND(
                                IF(?empreinteCarbone <= 1, 100,
                                IF(?empreinteCarbone <= 5, 80,
                                IF(?empreinteCarbone <= 15, 60,
                                IF(?empreinteCarbone <= 30, 40,
                                20)))) AS ?scoreDurabilite
                            )
                        }
                        GROUP BY ?individu
                    }
                    
                    BIND(IF(BOUND(?scoreDurabiliteMoyen), ?scoreDurabiliteMoyen, 60) AS ?scoreDurabiliteMoyen)
                    
                    # Estimer l'empreinte totale (kg CO2/jour)
                    BIND(?scoreDurabiliteMoyen / 10 AS ?empreinteTotaleEstimee)
                    
                    # Compter les routines actives
                    OPTIONAL {
                        SELECT ?individu (COUNT(?routine) AS ?nombreRoutines) WHERE {
                            ?routine rdf:type ecobite:RoutineQuotidienne .
                            ?routine ecobite:individu ?individu .
                            ?routine ecobite:actif true .
                        }
                        GROUP BY ?individu
                    }
                    
                    BIND(IF(BOUND(?nombreRoutines), ?nombreRoutines, 0) AS ?nombreRoutines)
                    
                    # Évaluer le niveau d'engagement écologique
                    BIND(
                        IF(?scoreDurabiliteMoyen >= 80 && ?nombreRoutines >= 3, "Éco-champion",
                        IF(?scoreDurabiliteMoyen >= 70 && ?nombreRoutines >= 2, "Éco-engagé",
                        IF(?scoreDurabiliteMoyen >= 60 && ?nombreRoutines >= 1, "Éco-conscient",
                        IF(?scoreDurabiliteMoyen >= 50, "Éco-débutant",
                        "Sensibilisation nécessaire")))) AS ?niveauEngagement
                    )
                    
                    # Recommandation globale personnalisée
                    BIND(
                        IF(?niveauEngagement = "Éco-champion", "Maintenir excellence - Devenir ambassadeur",
                        IF(?niveauEngagement = "Éco-engagé", "Optimiser routines existantes",
                        IF(?niveauEngagement = "Éco-conscient", "Ajouter 1-2 routines durables",
                        IF(?niveauEngagement = "Éco-débutant", "Commencer par alimentation locale/saison",
                        "Formation écologie + 1 routine simple")))) AS ?recommandationGlobale
                    )
                }
                ORDER BY DESC(?scoreDurabiliteMoyen) ?niveauEngagement
            '''
        },
        
        'crud_empreinte_delete': {
            'title': 'DELETE - Empreintes Carbone Obsolètes ou Erronées',
            'description': 'Identifier les empreintes carbone à supprimer ou corriger',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?empreinte ?nomAliment ?empreinteCarbone ?raisonSuppression ?actionRecommandee ?urgence
                WHERE {
                    ?empreinte rdf:type ecobite:EmpreinteCarbone .
                    ?empreinte rdfs:label ?nomAliment .
                    ?empreinte ecobite:valeur ?empreinteCarbone .
                    
                    OPTIONAL { ?empreinte ecobite:description ?description . }
                    
                    # Critères de suppression basés sur valeurs problématiques
                    BIND(
                        IF(?empreinteCarbone <= 0, "Valeur invalide (≤0)",
                        IF(?empreinteCarbone > 100, "Valeur irréaliste (>100 kg CO2/kg)",
                        IF(?empreinteCarbone > 50, "Valeur suspecte (>50 kg CO2/kg)",
                        IF(CONTAINS(LCASE(?nomAliment), "test") || CONTAINS(LCASE(?nomAliment), "temp"), "Données de test",
                        IF(STRLEN(?nomAliment) < 2, "Nom invalide",
                        "Valeur correcte"))))) AS ?raisonSuppression
                    )
                    
                    # Action recommandée selon le problème
                    BIND(
                        IF(?raisonSuppression = "Valeur invalide (≤0)", "Supprimer immédiatement - Données corrompues",
                        IF(?raisonSuppression = "Valeur irréaliste (>100 kg CO2/kg)", "Supprimer - Erreur de saisie évidente",
                        IF(?raisonSuppression = "Données de test", "Supprimer - Données temporaires",
                        IF(?raisonSuppression = "Nom invalide", "Corriger nom ou supprimer",
                        IF(?raisonSuppression != "Valeur correcte", "Vérifier et corriger si nécessaire",
                        "Conserver"))))) AS ?actionRecommandee
                    )
                    
                    # Niveau d'urgence
                    BIND(
                        IF(?empreinteCarbone <= 0 || ?empreinteCarbone > 100, "URGENTE",
                        IF(?empreinteCarbone > 50, "HAUTE",
                        IF(CONTAINS(?nomAliment, "test"), "MOYENNE",
                        "FAIBLE"))) AS ?urgence
                    )
                    
                    # Filtrer seulement ceux nécessitant une action
                    FILTER(?raisonSuppression != "Valeur correcte")
                }
                ORDER BY ?urgence DESC(?empreinteCarbone) ?nomAliment
            '''
        },
        
        'crud_routine_update': {
            'title': 'UPDATE - Optimisation Routines selon Performance',
            'description': 'Analyser les routines nécessitant optimisation selon performance',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?routineActuelle ?frequenceSuggeree ?dureeOptimale ?ameliorationPossible ?actionRecommandee
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    
                    # Score nutritionnel pour évaluer performance
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    }
                    
                    BIND(IF(BOUND(?scoreNutritionnel), ?scoreNutritionnel, 50) AS ?scoreNutritionnel)
                    
                    # Routine actuelle suggérée
                    BIND(
                        IF(?age < 30, 
                            IF(?scoreNutritionnel > 70, "Routine Éco-Sportive", "Routine Éco-Débutant"),
                        IF(?age < 50,
                            IF(?scoreNutritionnel > 70, "Routine Familiale Durable", "Routine Équilibre Vie-Écologie"),
                        "Routine Senior Éco-responsable")) AS ?routineActuelle
                    )
                    
                    # Fréquence optimisée selon performance
                    BIND(
                        IF(?scoreNutritionnel < 40, "hebdomadaire",
                        IF(?scoreNutritionnel < 60, "3 fois par semaine",
                        IF(?scoreNutritionnel < 80, "quotidienne",
                        "quotidienne intensive"))) AS ?frequenceSuggeree
                    )
                    
                    # Durée optimale selon âge et performance
                    BIND(
                        IF(?age < 30 && ?scoreNutritionnel > 70, 45,
                        IF(?age < 30, 30,
                        IF(?age < 50 && ?scoreNutritionnel > 70, 35,
                        IF(?age < 50, 25,
                        20)))) AS ?dureeOptimale
                    )
                    
                    # Amélioration possible selon score actuel
                    BIND(
                        IF(?scoreNutritionnel < 40, "Amélioration +30-40% possible",
                        IF(?scoreNutritionnel < 60, "Amélioration +20-30% possible",
                        IF(?scoreNutritionnel < 80, "Amélioration +10-20% possible",
                        "Optimisation fine +5-10% possible"))) AS ?ameliorationPossible
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?scoreNutritionnel < 40, "Réviser complètement la routine",
                        IF(?scoreNutritionnel < 60, "Augmenter fréquence ou durée",
                        IF(?scoreNutritionnel < 80, "Optimiser timing et intensité",
                        "Maintenir et affiner routine actuelle"))) AS ?actionRecommandee
                    )
                    
                    # Filtrer seulement ceux nécessitant optimisation
                    FILTER(?scoreNutritionnel < 80)
                }
                ORDER BY ?scoreNutritionnel ?age
            '''
        },
        
        'crud_routine_delete': {
            'title': 'DELETE - Routines Abandonnées ou Inefficaces',
            'description': 'Identifier les routines à supprimer ou archiver',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?routine ?nomRoutine ?frequence ?duree ?coherenceScore ?raisonSuppression ?actionRecommandee ?priorite
                WHERE {
                    ?routine rdf:type ecobite:RoutineQuotidienne .
                    ?routine rdfs:label ?nomRoutine .
                    ?routine ecobite:frequence ?frequence .
                    ?routine ecobite:duree ?duree .
                    
                    OPTIONAL { ?routine ecobite:actif ?actif . }
                    OPTIONAL { ?routine ecobite:dateCreation ?dateCreation . }
                    
                    # Calculer score de cohérence
                    BIND(
                        IF(?frequence = "quotidienne" && ?duree >= 30, 90,
                        IF(?frequence = "quotidienne" && ?duree >= 15, 80,
                        IF(?frequence = "hebdomadaire" && ?duree >= 60, 75,
                        IF(?frequence = "hebdomadaire" && ?duree >= 30, 65,
                        40)))) AS ?coherenceScore
                    )
                    
                    # Critères de suppression
                    BIND(
                        IF(BOUND(?actif) && ?actif = false, "Routine désactivée",
                        IF(?duree <= 0, "Durée invalide",
                        IF(?duree > 480, "Durée irréaliste (>8h)",
                        IF(?coherenceScore < 30, "Routine inefficace - Score très faible",
                        IF(CONTAINS(LCASE(?nomRoutine), "test") || CONTAINS(LCASE(?nomRoutine), "temp"), "Routine de test",
                        IF(STRLEN(?nomRoutine) < 3, "Nom invalide",
                        "Routine valide")))))) AS ?raisonSuppression
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?raisonSuppression = "Routine désactivée", "Archiver - Routine abandonnée par utilisateur",
                        IF(?raisonSuppression = "Durée invalide", "Supprimer - Données corrompues",
                        IF(?raisonSuppression = "Routine de test", "Supprimer - Données temporaires",
                        IF(?raisonSuppression = "Routine inefficace - Score très faible", "Réviser ou supprimer",
                        IF(?raisonSuppression != "Routine valide", "Corriger les paramètres",
                        "Conserver"))))) AS ?actionRecommandee
                    )
                    
                    # Priorité d'action
                    BIND(
                        IF(?duree <= 0 || ?duree > 480, "URGENTE",
                        IF(?coherenceScore < 30, "HAUTE",
                        IF(BOUND(?actif) && ?actif = false, "MOYENNE",
                        "FAIBLE"))) AS ?priorite
                    )
                    
                    # Filtrer seulement ceux nécessitant une action
                    FILTER(?raisonSuppression != "Routine valide")
                }
                ORDER BY ?priorite DESC(?coherenceScore) ?nomRoutine
            '''
        },
        
        'durabilite_statistiques': {
            'title': 'STATISTIQUES - Module Durabilité et Routine Complètes',
            'description': 'Vue d\'ensemble complète de l\'impact écologique',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?statistique ?valeur ?details
                WHERE {
                    {
                        # Empreintes carbone enregistrées
                        SELECT ("Empreintes carbone" AS ?statistique) (COUNT(?empreinte) AS ?valeur) ("Aliments avec impact calculé" AS ?details) WHERE {
                            ?empreinte rdf:type ecobite:EmpreinteCarbone .
                        }
                    }
                    UNION
                    {
                        # Routines quotidiennes actives
                        SELECT ("Routines actives" AS ?statistique) (COUNT(?routine) AS ?valeur) ("Habitudes durables en cours" AS ?details) WHERE {
                            ?routine rdf:type ecobite:RoutineQuotidienne .
                            ?routine ecobite:actif true .
                        }
                    }
                    UNION
                    {
                        # Score durabilité moyen
                        SELECT ("Score durabilité moyen" AS ?statistique) (ROUND(AVG(?scoreDurabilite)) AS ?valeur) ("Sur tous les aliments" AS ?details) WHERE {
                            ?empreinte rdf:type ecobite:EmpreinteCarbone .
                            ?empreinte ecobite:valeur ?empreinteCarbone .
                            BIND(
                                IF(?empreinteCarbone <= 1, 100,
                                IF(?empreinteCarbone <= 5, 80,
                                IF(?empreinteCarbone <= 15, 60,
                                IF(?empreinteCarbone <= 30, 40,
                                20)))) AS ?scoreDurabilite
                            )
                        }
                    }
                    UNION
                    {
                        # Utilisateurs éco-engagés
                        SELECT ("Utilisateurs éco-engagés" AS ?statistique) (COUNT(DISTINCT ?individu) AS ?valeur) ("Avec routines durables" AS ?details) WHERE {
                            ?routine rdf:type ecobite:RoutineQuotidienne .
                            ?routine ecobite:individu ?individu .
                            ?routine ecobite:actif true .
                        }
                    }
                }
                ORDER BY ?statistique
            '''
        },
        
        # ========================================
        # UTILISATEUR + SCORE BIEN-ÊTRE CRUD
        # ========================================
        
        'crud_utilisateur_create': {
            'title': 'CREATE - Nouveau Profil Utilisateur Complet',
            'description': 'Créer de nouveaux profils utilisateurs avec informations personnelles',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?poids ?taille ?sexe ?imc ?categorieIMC ?objectifSuggeré ?prioritéSanté
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:sexe ?sexe .
                    
                    # Calculer IMC
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Catégorie IMC selon OMS
                    BIND(
                        IF(?imc < 18.5, "Maigreur",
                        IF(?imc < 25, "Normal",
                        IF(?imc < 30, "Surpoids",
                        "Obésité"))) AS ?categorieIMC
                    )
                    
                    # Objectif suggéré selon profil
                    BIND(
                        IF(?categorieIMC = "Maigreur", "Prise de poids saine + Renforcement musculaire",
                        IF(?categorieIMC = "Normal", 
                            IF(?age < 30, "Maintien forme + Performance sportive",
                            IF(?age < 50, "Maintien santé + Prévention",
                            "Maintien mobilité + Bien-être")),
                        IF(?categorieIMC = "Surpoids", "Perte de poids progressive + Activité physique",
                        "Perte de poids médicalisée + Suivi nutritionnel"))) AS ?objectifSuggeré
                    )
                    
                    # Priorité santé selon âge et IMC
                    BIND(
                        IF(?categorieIMC = "Obésité" || ?age > 60, "HAUTE - Suivi médical recommandé",
                        IF(?categorieIMC = "Surpoids" || ?categorieIMC = "Maigreur", "MOYENNE - Accompagnement conseillé",
                        "FAIBLE - Suivi préventif")) AS ?prioritéSanté
                    )
                    
                    # Filtrer nouveaux profils (sans score bien-être existant)
                    FILTER NOT EXISTS {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                    }
                }
                ORDER BY ?prioritéSanté DESC(?imc) ?age
            '''
        },
        
        'crud_utilisateur_read': {
            'title': 'READ - Profils Utilisateurs pour Dashboard',
            'description': 'Récupérer données profil pour affichage dashboard personnalisé',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?poids ?taille ?sexe ?imc ?categorieIMC ?scoreTotal ?statutActivité ?recommandationDashboard
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    ?individu ecobite:sexe ?sexe .
                    
                    # Score bien-être si disponible
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreTotal ?scoreTotal .
                    }
                    
                    BIND(IF(BOUND(?scoreTotal), ?scoreTotal, 0) AS ?scoreTotal)
                    
                    # Calculer IMC
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Catégorie IMC
                    BIND(
                        IF(?imc < 18.5, "Maigreur",
                        IF(?imc < 25, "Normal",
                        IF(?imc < 30, "Surpoids",
                        "Obésité"))) AS ?categorieIMC
                    )
                    
                    # Statut d'activité selon score
                    BIND(
                        IF(?scoreTotal = 0, "Nouveau - Profil à compléter",
                        IF(?scoreTotal < 40, "Inactif - Motivation nécessaire",
                        IF(?scoreTotal < 60, "Modérément actif - Progression possible",
                        IF(?scoreTotal < 80, "Actif - Bon rythme",
                        "Très actif - Excellent niveau")))) AS ?statutActivité
                    )
                    
                    # Recommandation pour dashboard
                    BIND(
                        IF(?scoreTotal = 0, "Commencer par définir vos objectifs santé",
                        IF(?scoreTotal < 40, "Reprendre une activité physique douce",
                        IF(?scoreTotal < 60, "Augmenter progressivement vos activités",
                        IF(?scoreTotal < 80, "Maintenir le rythme et diversifier",
                        "Optimiser performance et partager expérience")))) AS ?recommandationDashboard
                    )
                }
                ORDER BY DESC(?scoreTotal) ?age
            '''
        },
        
        'crud_utilisateur_update': {
            'title': 'UPDATE - Évolution Profils Utilisateurs',
            'description': 'Mettre à jour informations utilisateur selon évolution',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?imcActuel ?categorieActuelle ?evolutionSuggérée ?nouvelObjectif ?actionRequise
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    
                    # Score actuel pour évaluer progression
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreTotal ?scoreTotal .
                    }
                    
                    BIND(IF(BOUND(?scoreTotal), ?scoreTotal, 50) AS ?scoreTotal)
                    
                    # IMC actuel
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imcActuel)
                    
                    # Catégorie actuelle
                    BIND(
                        IF(?imcActuel < 18.5, "Maigreur",
                        IF(?imcActuel < 25, "Normal",
                        IF(?imcActuel < 30, "Surpoids",
                        "Obésité"))) AS ?categorieActuelle
                    )
                    
                    # Évolution suggérée selon score et IMC
                    BIND(
                        IF(?scoreTotal > 80 && ?categorieActuelle = "Normal", "Maintien excellence",
                        IF(?scoreTotal > 60 && ?categorieActuelle = "Normal", "Optimisation performance",
                        IF(?categorieActuelle = "Surpoids" && ?scoreTotal < 60, "Perte poids + Activité",
                        IF(?categorieActuelle = "Maigreur", "Prise poids + Nutrition",
                        IF(?categorieActuelle = "Obésité", "Programme médical intensif",
                        "Amélioration générale"))))) AS ?evolutionSuggérée
                    )
                    
                    # Nouvel objectif selon évolution
                    BIND(
                        IF(?evolutionSuggérée = "Maintien excellence", "Devenir coach communautaire",
                        IF(?evolutionSuggérée = "Optimisation performance", "Atteindre 90+ score bien-être",
                        IF(?evolutionSuggérée = "Perte poids + Activité", "Perdre 5-10% poids corporel",
                        IF(?evolutionSuggérée = "Prise poids + Nutrition", "Gain 3-5kg masse musculaire",
                        IF(?evolutionSuggérée = "Programme médical intensif", "Suivi médical + perte 10%+",
                        "Améliorer score bien-être +20 points"))))) AS ?nouvelObjectif
                    )
                    
                    # Action requise
                    BIND(
                        IF(?evolutionSuggérée = "Programme médical intensif", "Consultation médicale urgente",
                        IF(?evolutionSuggérée = "Maintien excellence", "Rôle de mentor",
                        IF(CONTAINS(?evolutionSuggérée, "poids"), "Révision plan nutritionnel",
                        "Ajustement programme activité"))) AS ?actionRequise
                    )
                    
                    # Filtrer ceux nécessitant mise à jour
                    FILTER(?evolutionSuggérée != "Maintien excellence")
                }
                ORDER BY ?evolutionSuggérée ?imcActuel
            '''
        },
        
        'crud_score_create': {
            'title': 'CREATE - Calcul Automatique Scores Bien-être',
            'description': 'Calculer scores basés sur nutrition, activité physique et durabilité',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?scorePhysiqueCalculé ?scoreNutritionnelCalculé ?scoreDurabilitéCalculé ?scoreTotalCalculé ?niveauBienÊtre
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    ?individu ecobite:poids ?poids .
                    ?individu ecobite:taille ?taille .
                    
                    # Calculer IMC pour score physique de base
                    BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                    
                    # Score physique basé sur IMC et âge
                    BIND(
                        IF(?imc >= 18.5 && ?imc < 25, 
                            IF(?age < 30, 85, IF(?age < 50, 80, 75)),
                        IF(?imc < 18.5, 
                            IF(?age < 30, 70, 65),
                        IF(?imc < 30, 
                            IF(?age < 50, 70, 65),
                        50))) AS ?scorePhysiqueCalculé
                    )
                    
                    # Score nutritionnel basé sur données disponibles
                    OPTIONAL {
                        ?alimentation rdf:type ecobite:Alimentation .
                        ?alimentation ecobite:individu ?individu .
                        ?alimentation ecobite:regime ?regime .
                    }
                    
                    BIND(
                        IF(BOUND(?regime), 
                            IF(?age < 30, 75, IF(?age < 50, 70, 65)),
                        50) AS ?scoreNutritionnelCalculé
                    )
                    
                    # Score durabilité basé sur empreinte carbone
                    OPTIONAL {
                        ?empreinte rdf:type ecobite:EmpreinteCarbone .
                        ?empreinte ecobite:valeur ?empreinteCarbone .
                        FILTER(?empreinteCarbone <= 5)
                    }
                    
                    BIND(
                        IF(BOUND(?empreinteCarbone), 
                            IF(?empreinteCarbone <= 1, 90,
                            IF(?empreinteCarbone <= 3, 80, 70)),
                        60) AS ?scoreDurabilitéCalculé
                    )
                    
                    # Score total pondéré
                    BIND((?scorePhysiqueCalculé * 0.4 + ?scoreNutritionnelCalculé * 0.4 + ?scoreDurabilitéCalculé * 0.2) AS ?scoreTotalCalculé)
                    
                    # Niveau de bien-être
                    BIND(
                        IF(?scoreTotalCalculé >= 85, "Excellent - Modèle communautaire",
                        IF(?scoreTotalCalculé >= 75, "Très bon - Progression constante",
                        IF(?scoreTotalCalculé >= 65, "Bon - Sur la bonne voie",
                        IF(?scoreTotalCalculé >= 55, "Moyen - Amélioration nécessaire",
                        "Faible - Accompagnement requis")))) AS ?niveauBienÊtre
                    )
                    
                    # Filtrer ceux sans score existant
                    FILTER NOT EXISTS {
                        ?scoreExistant rdf:type ecobite:ScoreBienÊtre .
                        ?scoreExistant ecobite:appartientÀ ?individu .
                    }
                }
                ORDER BY DESC(?scoreTotalCalculé) ?age
            '''
        },
        
        'crud_score_read': {
            'title': 'READ - Historique Scores et Progression',
            'description': 'Lire historique scores pour affichage progression dans le temps',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?scorePhysique ?scoreNutritionnel ?scoreTotal ?tendanceProgression ?recommandationSuivi
                WHERE {
                    ?score rdf:type ecobite:ScoreBienÊtre .
                    ?score ecobite:appartientÀ ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?score ecobite:scorePhysique ?scorePhysique .
                    ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    ?score ecobite:scoreTotal ?scoreTotal .
                    
                    # Analyser tendance selon scores actuels
                    BIND(
                        IF(?scorePhysique > ?scoreNutritionnel + 10, "Physique dominant - Équilibrer nutrition",
                        IF(?scoreNutritionnel > ?scorePhysique + 10, "Nutrition dominante - Renforcer activité",
                        IF(?scoreTotal > 80, "Progression excellente - Maintenir",
                        IF(?scoreTotal > 60, "Progression positive - Continuer",
                        IF(?scoreTotal > 40, "Progression lente - Intensifier",
                        "Stagnation - Réviser stratégie"))))) AS ?tendanceProgression
                    )
                    
                    # Recommandation de suivi personnalisée
                    BIND(
                        IF(?scoreTotal >= 85, "Suivi mensuel - Rôle de mentor possible",
                        IF(?scoreTotal >= 70, "Suivi bi-mensuel - Optimisation fine",
                        IF(?scoreTotal >= 55, "Suivi hebdomadaire - Encouragement actif",
                        IF(?scoreTotal >= 40, "Suivi bi-hebdomadaire - Accompagnement renforcé",
                        "Suivi quotidien - Support intensif requis")))) AS ?recommandationSuivi
                    )
                }
                ORDER BY DESC(?scoreTotal) ?individuNom
            '''
        },
        
        'crud_score_update': {
            'title': 'UPDATE - Mise à Jour Scores après Activités',
            'description': 'Mettre à jour scores après nouvelle activité ou repas enregistré',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?scoreActuel ?nouveauScoreEstimé ?evolutionScore ?impactActivité ?actionSuivante
                WHERE {
                    ?score rdf:type ecobite:ScoreBienÊtre .
                    ?score ecobite:appartientÀ ?individu .
                    ?individu rdfs:label ?individuNom .
                    ?score ecobite:scoreTotal ?scoreActuel .
                    ?score ecobite:scorePhysique ?scorePhysique .
                    ?score ecobite:scoreNutritionnel ?scoreNutritionnel .
                    
                    # Vérifier activités récentes
                    OPTIONAL {
                        ?activite rdf:type ecobite:Activité .
                        ?activite ecobite:individu ?individu .
                        ?activite ecobite:duree ?dureeActivite .
                    }
                    
                    # Vérifier alimentations récentes
                    OPTIONAL {
                        ?alimentation rdf:type ecobite:Alimentation .
                        ?alimentation ecobite:individu ?individu .
                    }
                    
                    # Calculer nouveau score estimé selon activités
                    BIND(
                        IF(BOUND(?dureeActivite), 
                            ?scoreActuel + (?dureeActivite / 60 * 2),
                        IF(BOUND(?alimentation), 
                            ?scoreActuel + 1,
                        ?scoreActuel)) AS ?nouveauScoreEstimé
                    )
                    
                    # Limiter le score à 100 maximum
                    BIND(IF(?nouveauScoreEstimé > 100, 100, ?nouveauScoreEstimé) AS ?nouveauScoreEstimé)
                    
                    # Calculer évolution
                    BIND((?nouveauScoreEstimé - ?scoreActuel) AS ?evolutionScore)
                    
                    # Impact de l'activité
                    BIND(
                        IF(?evolutionScore > 5, "Impact positif significatif",
                        IF(?evolutionScore > 2, "Impact positif modéré",
                        IF(?evolutionScore > 0, "Impact positif léger",
                        IF(?evolutionScore = 0, "Aucun impact détecté",
                        "Impact négatif - Vérifier données")))) AS ?impactActivité
                    )
                    
                    # Action suivante recommandée
                    BIND(
                        IF(?nouveauScoreEstimé >= 90, "Maintenir rythme - Partager expérience",
                        IF(?nouveauScoreEstimé >= 80, "Continuer progression - Diversifier activités",
                        IF(?nouveauScoreEstimé >= 70, "Augmenter fréquence activités",
                        IF(?nouveauScoreEstimé >= 60, "Intensifier programme bien-être",
                        "Réviser complètement approche")))) AS ?actionSuivante
                    )
                    
                    # Filtrer ceux avec évolution significative
                    FILTER(?evolutionScore != 0)
                }
                ORDER BY DESC(?evolutionScore) ?scoreActuel
            '''
        },
        
        'crud_utilisateur_delete': {
            'title': 'DELETE - Archivage Profils Inactifs',
            'description': 'Identifier et archiver profils utilisateurs inactifs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?individuNom ?age ?scoreTotal ?raisonArchivage ?actionRecommandée ?prioritéArchivage
                WHERE {
                    ?individu rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individu rdfs:label ?individuNom .
                    ?individu ecobite:âge ?age .
                    
                    # Score bien-être pour évaluer activité
                    OPTIONAL {
                        ?score rdf:type ecobite:ScoreBienÊtre .
                        ?score ecobite:appartientÀ ?individu .
                        ?score ecobite:scoreTotal ?scoreTotal .
                    }
                    
                    BIND(IF(BOUND(?scoreTotal), ?scoreTotal, 0) AS ?scoreTotal)
                    
                    # Vérifier activité récente
                    OPTIONAL {
                        ?activite rdf:type ecobite:Activité .
                        ?activite ecobite:individu ?individu .
                    }
                    
                    OPTIONAL {
                        ?alimentation rdf:type ecobite:Alimentation .
                        ?alimentation ecobite:individu ?individu .
                    }
                    
                    # Critères d'archivage
                    BIND(
                        IF(?scoreTotal = 0 && !BOUND(?activite) && !BOUND(?alimentation), "Profil jamais utilisé",
                        IF(?scoreTotal < 20 && !BOUND(?activite), "Inactivité prolongée",
                        IF(CONTAINS(LCASE(?individuNom), "test") || CONTAINS(LCASE(?individuNom), "temp"), "Compte de test",
                        IF(?age < 13 || ?age > 120, "Âge invalide",
                        "Profil actif")))) AS ?raisonArchivage
                    )
                    
                    # Action recommandée
                    BIND(
                        IF(?raisonArchivage = "Profil jamais utilisé", "Archiver - Aucune utilisation",
                        IF(?raisonArchivage = "Inactivité prolongée", "Relance utilisateur puis archivage",
                        IF(?raisonArchivage = "Compte de test", "Supprimer - Données temporaires",
                        IF(?raisonArchivage = "Âge invalide", "Corriger données ou supprimer",
                        "Conserver - Profil actif")))) AS ?actionRecommandée
                    )
                    
                    # Priorité d'archivage
                    BIND(
                        IF(?raisonArchivage = "Compte de test", "HAUTE",
                        IF(?raisonArchivage = "Âge invalide", "HAUTE",
                        IF(?raisonArchivage = "Profil jamais utilisé", "MOYENNE",
                        IF(?raisonArchivage = "Inactivité prolongée", "FAIBLE",
                        "AUCUNE")))) AS ?prioritéArchivage
                    )
                    
                    # Filtrer seulement ceux nécessitant archivage
                    FILTER(?raisonArchivage != "Profil actif")
                }
                ORDER BY ?prioritéArchivage DESC(?scoreTotal)
            '''
        },
        
        'statistiques_bien_etre': {
            'title': 'STATISTIQUES - Évolution Bien-être Communauté',
            'description': 'Statistiques agrégées évolution bien-être communauté utilisateurs',
            'query': '''
                PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
                PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
                PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

                SELECT ?statistique ?valeur ?details
                WHERE {
                    {
                        # Nombre total d'utilisateurs
                        SELECT ("Utilisateurs totaux" AS ?statistique) (COUNT(?individu) AS ?valeur) ("Profils créés dans la communauté" AS ?details) WHERE {
                            ?individu rdf:type ?type .
                            ?type rdfs:subClassOf* ecobite:Individu .
                        }
                    }
                    UNION
                    {
                        # Utilisateurs avec scores
                        SELECT ("Utilisateurs actifs" AS ?statistique) (COUNT(?score) AS ?valeur) ("Avec scores bien-être calculés" AS ?details) WHERE {
                            ?score rdf:type ecobite:ScoreBienÊtre .
                        }
                    }
                    UNION
                    {
                        # Score moyen communauté
                        SELECT ("Score moyen communauté" AS ?statistique) (ROUND(AVG(?scoreTotal)) AS ?valeur) ("Bien-être global sur 100" AS ?details) WHERE {
                            ?score rdf:type ecobite:ScoreBienÊtre .
                            ?score ecobite:scoreTotal ?scoreTotal .
                        }
                    }
                    UNION
                    {
                        # Utilisateurs excellents (>85)
                        SELECT ("Champions bien-être" AS ?statistique) (COUNT(?score) AS ?valeur) ("Score > 85 - Modèles communauté" AS ?details) WHERE {
                            ?score rdf:type ecobite:ScoreBienÊtre .
                            ?score ecobite:scoreTotal ?scoreTotal .
                            FILTER(?scoreTotal > 85)
                        }
                    }
                    UNION
                    {
                        # Âge moyen utilisateurs
                        SELECT ("Âge moyen utilisateurs" AS ?statistique) (ROUND(AVG(?age)) AS ?valeur) ("Démographie communauté" AS ?details) WHERE {
                            ?individu rdf:type ?type .
                            ?type rdfs:subClassOf* ecobite:Individu .
                            ?individu ecobite:âge ?age .
                        }
                    }
                    UNION
                    {
                        # IMC moyen communauté
                        SELECT ("IMC moyen communauté" AS ?statistique) (ROUND(AVG(?imc) * 10) / 10 AS ?valeur) ("Santé physique globale" AS ?details) WHERE {
                            ?individu rdf:type ?type .
                            ?type rdfs:subClassOf* ecobite:Individu .
                            ?individu ecobite:poids ?poids .
                            ?individu ecobite:taille ?taille .
                            BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
                        }
                    }
                }
                ORDER BY ?statistique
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


# ====================
# Fuseki Integration Views
# ====================

@login_required
def fuseki_management(request):
    """Interface de gestion de Fuseki Server"""
    from .fuseki_connector import fuseki_connector
    from django.conf import settings
    
    # Tester la connexion
    fuseki_available = fuseki_connector.is_available()
    fuseki_info = None
    
    if fuseki_available:
        try:
            fuseki_info = fuseki_connector.get_dataset_info()
        except:
            pass
    
    # Informations locales
    local_triples = len(rdf_graph)
    
    # Configuration
    fuseki_enabled = getattr(settings, 'FUSEKI_ENABLED', False)
    fuseki_url = getattr(settings, 'FUSEKI_URL', 'http://localhost:3030')
    fuseki_dataset = getattr(settings, 'FUSEKI_DATASET', 'ecobites')
    
    context = {
        'fuseki_available': fuseki_available,
        'fuseki_info': fuseki_info,
        'local_triples': local_triples,
        'fuseki_enabled': fuseki_enabled,
        'fuseki_url': fuseki_url,
        'fuseki_dataset': fuseki_dataset,
    }
    
    return render(request, 'ontologie/fuseki_management.html', context)


@csrf_exempt
@login_required
def fuseki_sync_action(request):
    """Endpoint pour synchroniser avec Fuseki"""
    from .fuseki_connector import fuseki_connector
    
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    action = request.POST.get('action', 'test')
    
    try:
        if action == 'test':
            result = fuseki_connector.test_connection()
            return JsonResponse({
                'success': result['available'],
                'message': 'Connexion réussie' if result['available'] else 'Connexion échouée',
                'data': result
            })
            
        elif action == 'upload':
            fuseki_connector.upload_rdf_graph(rdf_graph)
            info = fuseki_connector.get_dataset_info()
            return JsonResponse({
                'success': True,
                'message': f'Données téléversées avec succès ({len(rdf_graph)} triplets)',
                'data': info
            })
            
        elif action == 'download':
            downloaded_graph = fuseki_connector.download_rdf_graph()
            # Remplacer le graphe local
            rdf_graph.remove((None, None, None))
            for triple in downloaded_graph:
                rdf_graph.add(triple)
            return JsonResponse({
                'success': True,
                'message': f'Données téléchargées avec succès ({len(rdf_graph)} triplets)',
                'data': {'triples_count': len(rdf_graph)}
            })
            
        elif action == 'clear':
            fuseki_connector.clear_dataset()
            return JsonResponse({
                'success': True,
                'message': 'Dataset Fuseki effacé avec succès'
            })
            
        elif action == 'info':
            info = fuseki_connector.get_dataset_info()
            return JsonResponse({
                'success': True,
                'data': info
            })
            
        else:
            return JsonResponse({'error': 'Action inconnue'}, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# End of file - all functions are properly defined above
