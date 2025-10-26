#!/usr/bin/env python
"""
Replace the current RDF data with your Protégé RDF file
"""

from rdflib import Graph
import os

def replace_rdf_data():
    """Replace current RDF data with your Protégé file"""

    # Path to your Protégé RDF file
    protege_rdf_file = 'c:/Users/maram/django/ecobite/YOUR_PROTEGE_FILE.rdf'

    # Current RDF file location
    current_rdf_file = 'c:/Users/maram/django/ecobite/ecobites_data.rdf'

    print("=== REPLACING RDF DATA ===")

    if not os.path.exists(protege_rdf_file):
        print(f"❌ Protégé RDF file not found: {protege_rdf_file}")
        print("Please update the path to your actual Protégé RDF file")
        return False

    try:
        # Load your Protégé file
        graph = Graph()
        graph.parse(protege_rdf_file, format='xml')

        # Save to current location
        graph.serialize(destination=current_rdf_file, format='xml')

        print("✅ Successfully replaced RDF data!"        print(f"New RDF file has {len(graph)} triples")

        return True

    except Exception as e:
        print(f"❌ Error replacing RDF data: {e}")
        return False

if __name__ == "__main__":
    print("Replace your current RDF data with Protégé file...")
    print("1. Update the 'protege_rdf_file' path in this script")
    print("2. Run: python replace_rdf_data.py")
    print("3. Restart Django server")

    # Uncomment to actually replace
    # replace_rdf_data()
