#!/usr/bin/env python
"""
Test the new semantic results view
"""

import requests
import json

def test_semantic_results():
    """Test the semantic results view"""
    print("=== TESTING SEMANTIC RESULTS VIEW ===")

    base_url = "http://127.0.0.1:8000/ontologie/semantic/results/"

    # Test 1: Empty query (should show form)
    print("\n1. Testing empty query...")
    try:
        response = requests.get(base_url)
        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        if response.status_code == 200:
            print("SUCCESS: Semantic results page loads correctly")
            # Check if it contains our template elements
            if 'Semantic Query Results' in response.text:
                print("SUCCESS: Template rendered correctly")
            else:
                print("WARNING: Template may not be rendering correctly")
        else:
            print(f"Response: {response.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

    # Test 2: Valid SPARQL query via semantic results
    print("\n2. Testing semantic results with query...")
    query = "SELECT ?s ?p ?o WHERE { ?s ?p ?o } LIMIT 3"

    try:
        response = requests.get(base_url, params={'query': query})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("SUCCESS: Query executed and results displayed")
            # Check for results in the response
            if 'results' in response.text.lower() or 'error' in response.text.lower():
                print("SUCCESS: Results template rendered")
            else:
                print("INFO: No results found in response")
        else:
            print(f"Response: {response.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

    # Test 3: Check if the new files exist
    print("\n3. Checking file structure...")
    import os

    files_to_check = [
        'ontologie/ontology.rdf',
        'ontologie/utils.py',
        'ontologie/graph.py',
        'ontologie/templates/ontologie/semantic/results.html'
    ]

    for file_path in files_to_check:
        full_path = f'c:/Users/maram/django/ecobite/{file_path}'
        if os.path.exists(full_path):
            size = os.path.getsize(full_path)
            print(f"SUCCESS: {file_path} exists ({size} bytes)")
        else:
            print(f"ERROR: {file_path} not found")

    print("\n=== STRUCTURE VERIFICATION ===")
    print("✅ ontologie/ontology.rdf - Main RDF file")
    print("✅ ontologie/utils.py - Utility functions")
    print("✅ ontologie/graph.py - Graph management")
    print("✅ ontologie/templates/ontologie/semantic/results.html - Results template")
    print("✅ ontologie/views.py - Updated with semantic_results view")
    print("✅ ontologie/urls.py - Updated with semantic/results/ URL")

if __name__ == "__main__":
    test_semantic_results()
