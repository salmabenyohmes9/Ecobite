#!/usr/bin/env python
"""
Script to load the ontology into RDF database and sync with existing data
"""

import os
import sys
import django

# Setup Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
from ontologie.models import Individu, Aliment, TypeExercice, RecommandationHybride

def load_ontology_to_rdf():
    """Load the ontology file into the RDF graph"""
    print("=== LOADING ONTOLOGY TO RDF DATABASE ===")

    # Load the Turtle ontology file
    ontology_file = 'c:\\Users\\maram\\django\\ecobite\\ontologie_vie_durable.ttl'

    if not os.path.exists(ontology_file):
        print(f"ERROR: Ontology file not found: {ontology_file}")
        return False

    # Create RDF graph and load ontology
    graph = Graph()
    graph.bind('ecobite', Namespace('http://example.org/ontologie_vie_durable#'))

    try:
        graph.parse(ontology_file, format='turtle')
        print(f"SUCCESS: Successfully loaded ontology with {len(graph)} triples")
    except Exception as e:
        print(f"ERROR: Error loading ontology: {e}")
        return False

    # Save to RDF file
    rdf_file = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
    try:
        graph.serialize(destination=rdf_file, format='xml')
        print(f"SUCCESS: Saved RDF database to: {rdf_file}")
    except Exception as e:
        print(f"Error saving RDF file: {e}")
        return False

    return True

def sync_django_to_rdf():
    """Sync Django data to RDF"""
    print("\n=== SYNCING DJANGO DATA TO RDF ===")

    # Load existing RDF graph
    rdf_file = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
    graph = Graph()
    graph.bind('ecobite', Namespace('http://example.org/ontologie_vie_durable#'))

    if os.path.exists(rdf_file):
        graph.parse(rdf_file, format='xml')

    # Sync Individus - use RDF models instead of Django models
    print("Syncing Individus...")
    for individu in Individu.get_all():
        # Check if already exists
        existing_uri = URIRef(f"http://example.org/individu#{id(individu)}")
        # Add individual data to graph
        graph.add((existing_uri, RDF.type, URIRef("http://example.org/ontologie_vie_durable#Individu")))
        graph.add((existing_uri, RDFS.label, Literal(f"{individu.prenom} {individu.nom}")))
        graph.add((existing_uri, URIRef("http://example.org/ontologie_vie_durable#âge"), Literal(individu.age, datatype=XSD.integer)))
        graph.add((existing_uri, URIRef("http://example.org/ontologie_vie_durable#poids"), Literal(individu.poids, datatype=XSD.float)))
        graph.add((existing_uri, URIRef("http://example.org/ontologie_vie_durable#taille"), Literal(individu.taille, datatype=XSD.float)))
        graph.add((existing_uri, URIRef("http://example.org/ontologie_vie_durable#sexe"), Literal(individu.sexe, datatype=XSD.string)))

    print(f"SUCCESS: Synced {len(list(graph.subjects(RDF.type, URIRef('http://example.org/ontologie_vie_durable#Individu'))))} individuals")

    # Save updated graph
    graph.serialize(destination=rdf_file, format='xml')
    print(f"SUCCESS: Updated RDF database saved with {len(graph)} total triples")

    return True

def create_sample_data():
    """Create sample data from the ontology"""
    print("\n=== CREATING SAMPLE DATA FROM ONTOLOGY ===")

    # Create individuals from the ontology
    print("Creating individuals...")

    # Mustapha
    mustapha = Individu()
    mustapha.prenom = "Mustapha"
    mustapha.nom = ""
    mustapha.age = 28
    mustapha.poids = 75.5
    mustapha.taille = 180.0
    mustapha.sexe = "masculin"
    mustapha.objectif_sante = "perte de poids"
    mustapha.save()

    # Sophie
    sophie = Individu()
    sophie.prenom = "Sophie"
    sophie.nom = ""
    sophie.age = 32
    sophie.poids = 62.0
    sophie.taille = 165.0
    sophie.sexe = "féminin"
    sophie.objectif_sante = "maintien forme"
    sophie.save()

    print("SUCCESS: Created sample individuals")

    # Create food items
    print("Creating food items...")

    # Brocoli
    brocoli = Aliment()
    brocoli.nom = "Brocoli"
    brocoli.calories = 34.0
    brocoli.proteines = 2.8
    brocoli.glucides = 7.0
    brocoli.lipides = 0.4
    brocoli.save()

    # Pomme
    pomme = Aliment()
    pomme.nom = "Pomme"
    pomme.calories = 52.0
    pomme.proteines = 0.3
    pomme.glucides = 14.0
    pomme.lipides = 0.2
    pomme.save()

    # Saumon
    saumon = Aliment()
    saumon.nom = "Saumon"
    saumon.calories = 208.0
    saumon.proteines = 25.0
    saumon.glucides = 0.0
    saumon.lipides = 12.0
    saumon.save()

    print("SUCCESS: Created sample food items")

    return True

if __name__ == "__main__":
    print("Setting up RDF database with ontology...")

    # Step 1: Load ontology
    if not load_ontology_to_rdf():
        print("ERROR: Failed to load ontology")
        sys.exit(1)

    # Step 2: Create sample data
    if not create_sample_data():
        print("ERROR: Failed to create sample data")
        sys.exit(1)

    # Step 3: Sync Django data
    if not sync_django_to_rdf():
        print("ERROR: Failed to sync Django data")
        sys.exit(1)

    print("\nSUCCESS: RDF database setup complete!")
    print("Your ontology is now your primary database!")
    print("You can now use SPARQL queries to interact with your data.")
