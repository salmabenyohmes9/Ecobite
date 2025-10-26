#!/usr/bin/env python
"""
Simple conversion TTL to RDF
"""

from rdflib import Graph
import os

def convert_ttl_to_rdf():
    """Convert TTL to RDF format"""

    # Your TTL file
    TTL_FILE = 'c:/Users/maram/django/ecobite/ontologie_vie_durable.ttl'
    RDF_FILE = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'

    print("Converting TTL to RDF...")

    if not os.path.exists(TTL_FILE):
        print(f"TTL file not found: {TTL_FILE}")
        return False

    try:
        graph = Graph()
        graph.parse(TTL_FILE, format='turtle')

        print(f"Loaded {len(graph)} triples from TTL")

        graph.serialize(destination=RDF_FILE, format='xml')

        print(f"Converted to RDF: {RDF_FILE}")
        print("Restart Django server now!")

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    convert_ttl_to_rdf()
