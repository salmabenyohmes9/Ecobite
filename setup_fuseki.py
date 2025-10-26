#!/usr/bin/env python
"""
Set up Fuseki SPARQL server for your RDF data
"""

import subprocess
import os
import time
import requests

def setup_fuseki():
    """Download and setup Apache Jena Fuseki"""

    print("=== SETTING UP FUSEKI ===")

    # Check if Fuseki is already running
    try:
        response = requests.get('http://localhost:3030', timeout=2)
        print("✅ Fuseki is already running!")
        return True
    except:
        print("Fuseki not running, need to start it...")

    # Path to your Protégé RDF file
    protege_rdf_file = 'c:/Users/maram/django/ecobite/YOUR_PROTEGE_FILE.rdf'

    if not os.path.exists(protege_rdf_file):
        print(f"❌ Protégé RDF file not found: {protege_rdf_file}")
        print("Please update the path to your actual Protégé RDF file")
        return False

    print("To use Fuseki:")
    print("1. Download Fuseki from: https://jena.apache.org/download/")
    print("2. Extract and run: fuseki-server.bat (Windows)")
    print("3. Create dataset with your RDF file")
    print("4. Update Django views to query Fuseki instead of local RDF")

    return True

def update_views_for_fuseki():
    """Update Django views to use Fuseki instead of local RDF"""

    print("\n=== UPDATING VIEWS FOR FUSEKI ===")

    # Read current views.py
    views_file = 'c:/Users/maram/django/ecobite/ontologie/views.py'

    if not os.path.exists(views_file):
        print("❌ Views file not found")
        return False

    # This would modify the views to use Fuseki endpoints
    print("To update views for Fuseki:")
    print("1. Install SPARQLWrapper: pip install SPARQLWrapper")
    print("2. Update views.py to query Fuseki instead of local RDF")
    print("3. Example query to Fuseki:")

    print("""
# In your Django views, replace:
results = list(rdf_graph.query(query))

# With:
from SPARQLWrapper import SPARQLWrapper, JSON

sparql = SPARQLWrapper("http://localhost:3030/your-dataset/query")
sparql.setQuery(query)
sparql.setReturnFormat(JSON)
results = sparql.query().convert()
""")

    return True

if __name__ == "__main__":
    print("=== FUSEKI SETUP GUIDE ===")
    print("Fuseki is a SPARQL server that runs independently of Django")
    print("It's useful for:")
    print("- Better performance with large RDF files")
    print("- Concurrent access from multiple applications")
    print("- Built-in SPARQL endpoint web interface")
    print("- Standard SPARQL protocol compliance")

    setup_fuseki()
    update_views_for_fuseki()

    print("\n=== RECOMMENDATION ===")
    print("For 2-day deadline: Use Option 1 (Replace RDF file)")
    print("For production: Use Option 2 (Fuseki server)")
    print("Both will work for your validation!")
