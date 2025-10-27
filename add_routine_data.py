#!/usr/bin/env python3
"""
Add routine quotidienne data to RDF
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
from rdflib.namespace import RDF, RDFS, XSD, OWL

def add_routine_classes_and_data():
    """Add RoutineQuotidienne class and sample data"""
    print("=== Adding RoutineQuotidienne classes and data ===")
    
    # Add RoutineQuotidienne class
    routine_class = URIRef('http://example.org/ontologie_vie_durable#RoutineQuotidienne')
    rdf_graph.add((routine_class, RDF.type, OWL.Class))
    rdf_graph.add((routine_class, RDFS.label, Literal('Routine Quotidienne')))
    rdf_graph.add((routine_class, RDFS.comment, Literal('Classe représentant les routines quotidiennes des individus')))
    
    # Add properties for routine
    heure_reveil = URIRef('http://example.org/ontologie_vie_durable#heureRéveil')
    rdf_graph.add((heure_reveil, RDF.type, OWL.DatatypeProperty))
    rdf_graph.add((heure_reveil, RDFS.domain, routine_class))
    rdf_graph.add((heure_reveil, RDFS.range, XSD.string))
    rdf_graph.add((heure_reveil, RDFS.label, Literal('heure réveil')))
    rdf_graph.add((heure_reveil, RDFS.comment, Literal('Heure de réveil habituelle')))
    
    heure_coucher = URIRef('http://example.org/ontologie_vie_durable#heureCoucher')
    rdf_graph.add((heure_coucher, RDF.type, OWL.DatatypeProperty))
    rdf_graph.add((heure_coucher, RDFS.domain, routine_class))
    rdf_graph.add((heure_coucher, RDFS.range, XSD.string))
    rdf_graph.add((heure_coucher, RDFS.label, Literal('heure coucher')))
    rdf_graph.add((heure_coucher, RDFS.comment, Literal('Heure de coucher habituelle')))
    
    nb_repas = URIRef('http://example.org/ontologie_vie_durable#nombreRepas')
    rdf_graph.add((nb_repas, RDF.type, OWL.DatatypeProperty))
    rdf_graph.add((nb_repas, RDFS.domain, routine_class))
    rdf_graph.add((nb_repas, RDFS.range, XSD.integer))
    rdf_graph.add((nb_repas, RDFS.label, Literal('nombre repas')))
    rdf_graph.add((nb_repas, RDFS.comment, Literal('Nombre de repas par jour')))
    
    duree_exercice_quotidien = URIRef('http://example.org/ontologie_vie_durable#duréeExerciceQuotidien')
    rdf_graph.add((duree_exercice_quotidien, RDF.type, OWL.DatatypeProperty))
    rdf_graph.add((duree_exercice_quotidien, RDFS.domain, routine_class))
    rdf_graph.add((duree_exercice_quotidien, RDFS.range, XSD.integer))
    rdf_graph.add((duree_exercice_quotidien, RDFS.label, Literal('durée exercice quotidien')))
    rdf_graph.add((duree_exercice_quotidien, RDFS.comment, Literal('Durée d\'exercice quotidien en minutes')))
    
    # Add object property to link individuals to routines
    a_routine = URIRef('http://example.org/ontologie_vie_durable#aRoutine')
    rdf_graph.add((a_routine, RDF.type, OWL.ObjectProperty))
    rdf_graph.add((a_routine, RDFS.domain, ECOBITE.Individu))
    rdf_graph.add((a_routine, RDFS.range, routine_class))
    rdf_graph.add((a_routine, RDFS.label, Literal('a routine')))
    rdf_graph.add((a_routine, RDFS.comment, Literal('Relation indiquant qu\'un individu a une routine')))
    
    # Add sample routine data
    # Routine de Marie
    routine_marie = URIRef('http://example.org/ontologie_vie_durable#RoutineMarie')
    rdf_graph.add((routine_marie, RDF.type, routine_class))
    rdf_graph.add((routine_marie, RDFS.label, Literal('Routine de Marie')))
    rdf_graph.add((routine_marie, heure_reveil, Literal('07:00')))
    rdf_graph.add((routine_marie, heure_coucher, Literal('23:00')))
    rdf_graph.add((routine_marie, nb_repas, Literal(3, datatype=XSD.integer)))
    rdf_graph.add((routine_marie, duree_exercice_quotidien, Literal(45, datatype=XSD.integer)))
    
    # Routine de Pierre
    routine_pierre = URIRef('http://example.org/ontologie_vie_durable#RoutinePierre')
    rdf_graph.add((routine_pierre, RDF.type, routine_class))
    rdf_graph.add((routine_pierre, RDFS.label, Literal('Routine de Pierre')))
    rdf_graph.add((routine_pierre, heure_reveil, Literal('06:30')))
    rdf_graph.add((routine_pierre, heure_coucher, Literal('22:30')))
    rdf_graph.add((routine_pierre, nb_repas, Literal(4, datatype=XSD.integer)))
    rdf_graph.add((routine_pierre, duree_exercice_quotidien, Literal(60, datatype=XSD.integer)))
    
    # Routine de Sophie
    routine_sophie = URIRef('http://example.org/ontologie_vie_durable#RoutineSophie')
    rdf_graph.add((routine_sophie, RDF.type, routine_class))
    rdf_graph.add((routine_sophie, RDFS.label, Literal('Routine de Sophie')))
    rdf_graph.add((routine_sophie, heure_reveil, Literal('07:30')))
    rdf_graph.add((routine_sophie, heure_coucher, Literal('23:30')))
    rdf_graph.add((routine_sophie, nb_repas, Literal(3, datatype=XSD.integer)))
    rdf_graph.add((routine_sophie, duree_exercice_quotidien, Literal(30, datatype=XSD.integer)))
    
    # Routine de Jean
    routine_jean = URIRef('http://example.org/ontologie_vie_durable#RoutineJean')
    rdf_graph.add((routine_jean, RDF.type, routine_class))
    rdf_graph.add((routine_jean, RDFS.label, Literal('Routine de Jean')))
    rdf_graph.add((routine_jean, heure_reveil, Literal('06:00')))
    rdf_graph.add((routine_jean, heure_coucher, Literal('22:00')))
    rdf_graph.add((routine_jean, nb_repas, Literal(5, datatype=XSD.integer)))
    rdf_graph.add((routine_jean, duree_exercice_quotidien, Literal(90, datatype=XSD.integer)))
    
    # Link individuals to their routines
    marie_uri = URIRef('http://example.org/ontologie_vie_durable#Marie')
    pierre_uri = URIRef('http://example.org/ontologie_vie_durable#Pierre')
    sophie_uri = URIRef('http://example.org/ontologie_vie_durable#Sophie')
    jean_uri = URIRef('http://example.org/ontologie_vie_durable#Jean')
    
    rdf_graph.add((marie_uri, a_routine, routine_marie))
    rdf_graph.add((pierre_uri, a_routine, routine_pierre))
    rdf_graph.add((sophie_uri, a_routine, routine_sophie))
    rdf_graph.add((jean_uri, a_routine, routine_jean))
    
    # Save the updated graph
    rdf_file = 'c:/Users/maram/django/Ecobite2/ontologie/ontology.rdf'
    rdf_graph.serialize(destination=rdf_file, format='xml')
    print(f"Added RoutineQuotidienne data and saved to {rdf_file}")

def test_routine_query():
    """Test routine query"""
    print("\n=== Testing Routine Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?routine ?nom ?reveil ?coucher ?repas ?exercice
    WHERE {
        ?routine rdf:type ecobite:RoutineQuotidienne .
        ?routine rdfs:label ?nom .
        ?routine ecobite:heureRéveil ?reveil .
        ?routine ecobite:heureCoucher ?coucher .
        ?routine ecobite:nombreRepas ?repas .
        ?routine ecobite:duréeExerciceQuotidien ?exercice .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Routine results: {len(results)}")
    
    for row in results:
        print(f"  {row[1]}: Réveil={row[2]}, Coucher={row[3]}, Repas={row[4]}, Exercice={row[5]}min")

def test_sustainability_query():
    """Test sustainability query"""
    print("\n=== Testing Sustainability Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?item ?nom ?empreinte ?saisonnalite
    WHERE {
        ?item rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:DurabilitéLifestyle .
        ?item rdfs:label ?nom .
        OPTIONAL { ?item ecobite:empreinteCarbone ?empreinte . }
        OPTIONAL { ?item ecobite:saisonnalité ?saisonnalite . }
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"Sustainability results: {len(results)}")
    
    for row in results:
        empreinte = f"{row[2]}kg CO2" if row[2] else "N/A"
        saisonnalite = row[3] if row[3] else "N/A"
        print(f"  {row[1]}: Empreinte={empreinte}, Saison={saisonnalite}")

if __name__ == '__main__':
    add_routine_classes_and_data()
    test_routine_query()
    test_sustainability_query()
