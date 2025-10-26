#!/usr/bin/env python
"""
Utility functions for ontology operations
"""

from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
import os
import json


def get_namespace_prefixes():
    """Return standard namespace prefixes for the ontology"""
    return {
        'ecobite': 'http://example.org/ontologie_vie_durable#',
        'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
        'rdfs': 'http://www.w3.org/2000/01/rdf-schema#',
        'owl': 'http://www.w3.org/2002/07/owl#',
        'xsd': 'http://www.w3.org/2001/XMLSchema#'
    }


def format_sparql_query(query, prefixes=None):
    """Format a SPARQL query with proper prefixes"""
    if prefixes is None:
        prefixes = get_namespace_prefixes()

    formatted_query = ""
    for prefix, uri in prefixes.items():
        formatted_query += f"PREFIX {prefix}: <{uri}>\n"

    formatted_query += "\n" + query
    return formatted_query


def validate_sparql_query(query):
    """Basic validation of SPARQL query syntax"""
    if not query or not query.strip():
        return False, "Query cannot be empty"

    query = query.strip()

    # Check for basic SPARQL keywords
    sparql_keywords = ['SELECT', 'CONSTRUCT', 'DESCRIBE', 'ASK', 'INSERT', 'DELETE']
    has_keyword = any(keyword in query.upper() for keyword in sparql_keywords)

    if not has_keyword:
        return False, "Query must contain a valid SPARQL operation (SELECT, CONSTRUCT, DESCRIBE, ASK, INSERT, DELETE)"

    return True, "Query is valid"


def get_query_statistics(results):
    """Get statistics from SPARQL query results"""
    if not results:
        return {'count': 0, 'execution_time': 0}

    count = len(results) if hasattr(results, '__len__') else 1

    return {
        'count': count,
        'execution_time': '< 1ms',  # In a real implementation, measure this
        'variables': getattr(results, 'vars', []) if hasattr(results, 'vars') else []
    }


def format_results_for_display(results, format_type='table'):
    """Format SPARQL results for different display types"""
    if format_type == 'json':
        return json.dumps(results, indent=2, default=str)

    elif format_type == 'table':
        if not results:
            return "No results found."

        # Convert to a format suitable for HTML tables
        formatted_results = []
        if hasattr(results, 'vars') and results.vars:
            # SPARQL Results format
            for binding in results.bindings:
                row = {}
                for var in results.vars:
                    if var in binding:
                        value = binding[var]
                        if value['type'] == 'uri':
                            row[var] = f"URI: {value['value']}"
                        else:
                            row[var] = value['value']
                    else:
                        row[var] = ''
                formatted_results.append(row)
        else:
            # Simple results format
            for i, result in enumerate(results):
                if isinstance(result, tuple):
                    formatted_results.append({f'var{i}': str(item) for i, item in enumerate(result)})
                else:
                    formatted_results.append({'result': str(result)})

        return formatted_results

    return str(results)


def create_sample_queries():
    """Return a dictionary of useful sample SPARQL queries"""
    return {
        'all_individuals': {
            'title': 'All Individuals',
            'description': 'List all individuals in the ontology',
            'query': '''
                SELECT ?individual ?label ?type
                WHERE {
                    ?individual rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Individu .
                    ?individual rdfs:label ?label .
                }
                ORDER BY ?label
            '''
        },
        'food_nutrition': {
            'title': 'Food Nutrition Analysis',
            'description': 'Nutritional information for all foods',
            'query': '''
                SELECT ?food ?name ?calories ?protein ?carbs ?fat
                WHERE {
                    ?food rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:Aliment .
                    ?food rdfs:label ?name .
                    OPTIONAL { ?food ecobite:caloriesAliment ?calories . }
                    OPTIONAL { ?food ecobite:protéines ?protein . }
                    OPTIONAL { ?food ecobite:glucides ?carbs . }
                    OPTIONAL { ?food ecobite:lipides ?fat . }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'exercise_activities': {
            'title': 'Exercise Activities',
            'description': 'Physical activities and their characteristics',
            'query': '''
                SELECT ?activity ?name ?duration ?calories ?intensity ?person
                WHERE {
                    ?activity rdf:type ?type .
                    ?type rdfs:subClassOf* ecobite:TypeExercice .
                    ?activity rdfs:label ?name .
                    OPTIONAL { ?activity ecobite:duréeExercice ?duration . }
                    OPTIONAL { ?activity ecobite:caloriesBrûlées ?calories . }
                    OPTIONAL { ?activity ecobite:intensitéExercice ?intensity . }
                    OPTIONAL {
                        ?activity ecobite:effectue ?person_uri .
                        ?person_uri rdfs:label ?person .
                    }
                }
                ORDER BY DESC(?calories)
            '''
        },
        'ontology_overview': {
            'title': 'Ontology Overview',
            'description': 'Overview of classes, properties, and individuals',
            'query': '''
                SELECT ?category (COUNT(?item) AS ?count)
                WHERE {
                    {
                        ?item rdf:type owl:Class .
                        BIND("Classes" AS ?category)
                    }
                    UNION
                    {
                        ?item rdf:type owl:ObjectProperty .
                        BIND("Object Properties" AS ?category)
                    }
                    UNION
                    {
                        ?item rdf:type owl:DatatypeProperty .
                        BIND("Datatype Properties" AS ?category)
                    }
                    UNION
                    {
                        ?item rdf:type ?class .
                        ?class rdf:type owl:Class .
                        FILTER(?item != ?class)
                        BIND("Individuals" AS ?category)
                    }
                }
                GROUP BY ?category
                ORDER BY ?category
            '''
        }
    }


def get_ontology_metadata():
    """Get metadata about the current ontology"""
    return {
        'name': 'Ontologie Vie Durable',
        'description': 'Ontologie modélisant les liens entre l\'alimentation, les habitudes de vie, l\'activité physique et la durabilité environnementale',
        'version': '1.0',
        'namespace': 'http://example.org/ontologie_vie_durable#',
        'languages': ['fr', 'en'],
        'authors': ['EcoBite Team'],
        'created': '2024'
    }


def export_ontology_formats(graph, base_uri='http://example.org/ontologie_vie_durable'):
    """Export ontology in multiple formats"""
    formats = {
        'xml': graph.serialize(format='xml'),
        'turtle': graph.serialize(format='turtle'),
        'json-ld': graph.serialize(format='json-ld'),
        'nt': graph.serialize(format='nt')
    }
    return formats


def create_visualization_data(graph):
    """Create data suitable for visualization (D3.js, etc.)"""
    # Extract classes and their hierarchy
    classes = []
    for class_uri in graph.subjects(RDF.type, OWL.Class):
        label = str(list(graph.objects(class_uri, RDFS.label))[0]) if list(graph.objects(class_uri, RDFS.label)) else str(class_uri).split('#')[-1]
        comment = str(list(graph.objects(class_uri, RDFS.comment))[0]) if list(graph.objects(class_uri, RDFS.comment)) else ""

        # Check for parent classes
        parents = []
        for parent in graph.objects(class_uri, RDFS.subClassOf):
            if parent != OWL.Thing:  # Exclude the root class
                parent_label = str(list(graph.objects(parent, RDFS.label))[0]) if list(graph.objects(parent, RDFS.label)) else str(parent).split('#')[-1]
                parents.append({
                    'uri': str(parent),
                    'label': parent_label
                })

        classes.append({
            'uri': str(class_uri),
            'label': label,
            'comment': comment,
            'parents': parents
        })

    # Extract properties
    properties = []
    for prop_uri in graph.subjects(RDF.type, OWL.ObjectProperty):
        label = str(list(graph.objects(prop_uri, RDFS.label))[0]) if list(graph.objects(prop_uri, RDFS.label)) else str(prop_uri).split('#')[-1]

        domains = [str(list(graph.objects(d, RDFS.label))[0]) if list(graph.objects(d, RDFS.label)) else str(d).split('#')[-1]
                  for d in graph.objects(prop_uri, RDFS.domain)]

        ranges = [str(list(graph.objects(r, RDFS.label))[0]) if list(graph.objects(r, RDFS.label)) else str(r).split('#')[-1]
                 for r in graph.objects(prop_uri, RDFS.range)]

        properties.append({
            'uri': str(prop_uri),
            'label': label,
            'type': 'ObjectProperty',
            'domain': domains,
            'range': ranges
        })

    for prop_uri in graph.subjects(RDF.type, OWL.DatatypeProperty):
        label = str(list(graph.objects(prop_uri, RDFS.label))[0]) if list(graph.objects(prop_uri, RDFS.label)) else str(prop_uri).split('#')[-1]

        domains = [str(list(graph.objects(d, RDFS.label))[0]) if list(graph.objects(d, RDFS.label)) else str(d).split('#')[-1]
                  for d in graph.objects(prop_uri, RDFS.domain)]

        ranges = [str(list(graph.objects(r, RDFS.label))[0]) if list(graph.objects(r, RDFS.label)) else str(r).split('#')[-1]
                 for r in graph.objects(prop_uri, RDFS.range)]

        properties.append({
            'uri': str(prop_uri),
            'label': label,
            'type': 'DatatypeProperty',
            'domain': domains,
            'range': ranges
        })

    return {
        'classes': classes,
        'properties': properties,
        'metadata': get_ontology_metadata()
    }
