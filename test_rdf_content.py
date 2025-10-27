#!/usr/bin/env python3
"""
Test script to check RDF content and add sample individuals
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph, ECOBITE
from rdflib import URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

def check_current_content():
    """Check what's currently in the RDF graph"""
    print(f"Total triples in RDF graph: {len(rdf_graph)}")
    
    # Check for individuals of type Individu
    individu_class = URIRef('http://example.org/ontologie_vie_durable#Individu')
    individuals = list(rdf_graph.subjects(RDF.type, individu_class))
    print(f"Direct Individu instances: {len(individuals)}")
    
    # Check for subclasses of Individu (Homme, Femme)
    homme_class = URIRef('http://example.org/ontologie_vie_durable#Homme')
    femme_class = URIRef('http://example.org/ontologie_vie_durable#Femme')
    
    hommes = list(rdf_graph.subjects(RDF.type, homme_class))
    femmes = list(rdf_graph.subjects(RDF.type, femme_class))
    
    print(f"Homme instances: {len(hommes)}")
    print(f"Femme instances: {len(femmes)}")
    
    # List all individuals with their properties
    all_individuals = individuals + hommes + femmes
    print(f"\nAll individuals found: {len(all_individuals)}")
    
    for individual in all_individuals:
        print(f"\nIndividual: {individual}")
        # Get label
        labels = list(rdf_graph.objects(individual, RDFS.label))
        if labels:
            print(f"  Label: {labels[0]}")
        
        # Check for weight and height
        poids = list(rdf_graph.objects(individual, ECOBITE.poids))
        taille = list(rdf_graph.objects(individual, ECOBITE.taille))
        age = list(rdf_graph.objects(individual, ECOBITE.âge))
        
        print(f"  Poids: {poids[0] if poids else 'None'}")
        print(f"  Taille: {taille[0] if taille else 'None'}")
        print(f"  Âge: {age[0] if age else 'None'}")

def add_sample_individuals():
    """Add sample individuals with complete data"""
    print("\n=== Adding sample individuals ===")
    
    # Marie - 25 ans, 65kg, 170cm
    marie_uri = URIRef('http://example.org/ontologie_vie_durable#Marie')
    rdf_graph.add((marie_uri, RDF.type, ECOBITE.Femme))
    rdf_graph.add((marie_uri, RDFS.label, Literal('Marie Dupont')))
    rdf_graph.add((marie_uri, ECOBITE.âge, Literal(25, datatype=XSD.integer)))
    rdf_graph.add((marie_uri, ECOBITE.poids, Literal(65.0, datatype=XSD.float)))
    rdf_graph.add((marie_uri, ECOBITE.taille, Literal(170.0, datatype=XSD.float)))
    rdf_graph.add((marie_uri, ECOBITE.sexe, Literal('F', datatype=XSD.string)))
    
    # Pierre - 30 ans, 80kg, 180cm
    pierre_uri = URIRef('http://example.org/ontologie_vie_durable#Pierre')
    rdf_graph.add((pierre_uri, RDF.type, ECOBITE.Homme))
    rdf_graph.add((pierre_uri, RDFS.label, Literal('Pierre Martin')))
    rdf_graph.add((pierre_uri, ECOBITE.âge, Literal(30, datatype=XSD.integer)))
    rdf_graph.add((pierre_uri, ECOBITE.poids, Literal(80.0, datatype=XSD.float)))
    rdf_graph.add((pierre_uri, ECOBITE.taille, Literal(180.0, datatype=XSD.float)))
    rdf_graph.add((pierre_uri, ECOBITE.sexe, Literal('M', datatype=XSD.string)))
    
    # Julie - 28 ans, 58kg, 165cm
    julie_uri = URIRef('http://example.org/ontologie_vie_durable#Julie')
    rdf_graph.add((julie_uri, RDF.type, ECOBITE.Femme))
    rdf_graph.add((julie_uri, RDFS.label, Literal('Julie Leroy')))
    rdf_graph.add((julie_uri, ECOBITE.âge, Literal(28, datatype=XSD.integer)))
    rdf_graph.add((julie_uri, ECOBITE.poids, Literal(58.0, datatype=XSD.float)))
    rdf_graph.add((julie_uri, ECOBITE.taille, Literal(165.0, datatype=XSD.float)))
    rdf_graph.add((julie_uri, ECOBITE.sexe, Literal('F', datatype=XSD.string)))
    
    # Save the updated graph
    rdf_file = 'c:/Users/maram/django/Ecobite2/ontologie/ontology.rdf'
    rdf_graph.serialize(destination=rdf_file, format='xml')
    print(f"Added 3 individuals and saved to {rdf_file}")

def test_sparql_query():
    """Test the basic SPARQL query"""
    print("\n=== Testing SPARQL Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Query results: {len(results)} individuals found")
    
    for row in results:
        print(f"  {row[1]} - Poids: {row[2]}kg, Taille: {row[3]}cm")

if __name__ == '__main__':
    print("=== RDF Content Analysis ===")
    check_current_content()
    add_sample_individuals()
    check_current_content()
    test_sparql_query()
