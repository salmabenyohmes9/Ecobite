#!/usr/bin/env python
"""
QUICK SETUP: Replace RDF with your Protégé file
"""

from rdflib import Graph
import os

def quick_replace_rdf():
    """Quickly replace RDF data with your Protégé file"""

    # UPDATE THIS PATH to your actual Protégé RDF file
    YOUR_PROTEGE_RDF_FILE = 'C:/Users/maram/Downloads/your_ontology.rdf'  # Change this!

    # Current RDF file location
    CURRENT_RDF_FILE = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'

    print("=== QUICK RDF REPLACEMENT ===")
    print(f"Looking for Protégé file: {YOUR_PROTEGE_RDF_FILE}")
    print(f"Will replace: {CURRENT_RDF_FILE}")

    if not os.path.exists(YOUR_PROTEGE_RDF_FILE):
        print("❌ Protégé RDF file not found!")
        print("Please update YOUR_PROTEGE_RDF_FILE path above")
        print("Your Protégé file should be in RDF/XML format (.rdf)")
        return False

    try:
        # Load your Protégé file
        graph = Graph()
        graph.parse(YOUR_PROTEGE_RDF_FILE, format='xml')

        print(f"✅ Loaded your Protégé file with {len(graph)} triples")

        # Save to current location
        graph.serialize(destination=CURRENT_RDF_FILE, format='xml')

        print(f"✅ Successfully replaced RDF data!")
        print(f"📊 New file has {len(graph)} triples")

        # Show some sample data
        print("\n📋 Sample data from your ontology:")
        count = 0
        for s, p, o in graph:
            if count < 3:
                print(f"  {s.split('#')[-1]} --{p.split('#')[-1]}--> {o}")
                count += 1

        print("
🔄 Next steps:"        print("1. Restart Django: python manage.py runserver")
        print("2. Test: http://127.0.0.1:8000/ontologie/")
        print("3. Test SPARQL: http://127.0.0.1:8000/ontologie/sparql/")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 QUICK SETUP FOR YOUR PROTÉGÉ RDF FILE")
    print("=" * 50)

    # Ask user for their file path
    protege_file = input("Enter path to your Protégé RDF file: ").strip()

    if protege_file:
        # Update the script with user's path
        with open(__file__, 'r') as f:
            content = f.read()

        content = content.replace("YOUR_PROTEGE_RDF_FILE = 'C:/Users/maram/Downloads/your_ontology.rdf'",
                                f"YOUR_PROTEGE_RDF_FILE = '{protege_file}'")

        with open(__file__, 'w') as f:
            f.write(content)

        print(f"✅ Updated with your file: {protege_file}")

        if quick_replace_rdf():
            print("\n🎉 SUCCESS! Your Protégé RDF is now integrated!")
        else:
            print("\n❌ Failed to replace RDF file")
    else:
        print("No file path provided. Please run again with your RDF file path.")
