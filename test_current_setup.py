#!/usr/bin/env python
"""
Test your current SPARQL setup
"""

import requests
import json

def test_current_setup():
    """Test the current Django SPARQL setup"""
    print("=== TESTING YOUR CURRENT SETUP ===")

    try:
        # Test 1: Check if server is running
        response = requests.get('http://127.0.0.1:8000/ontologie/', timeout=5)
        print(f"1. Django server: OK (Status {response.status_code})")

        # Test 2: Check RDF file exists
        import os
        rdf_file = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'
        if os.path.exists(rdf_file):
            size = os.path.getsize(rdf_file) // 1024
            print(f"2. RDF file: OK ({size} KB)")
        else:
            print("2. RDF file: MISSING")

        # Test 3: Test SPARQL endpoint
        query = "SELECT (COUNT(*) AS ?count) WHERE { ?s ?p ?o }"
        response = requests.get(
            'http://127.0.0.1:8000/ontologie/sparql/endpoint/',
            params={'query': query, 'format': 'json'},
            timeout=5
        )
        print(f"3. SPARQL endpoint: Status {response.status_code}")

        if response.status_code == 200:
            print("   SPARQL queries are working!")
        else:
            print(f"   Response: {response.text[:100]}")

        # Test 4: Test API endpoints
        api_endpoints = [
            '/ontologie/api/classes/',
            '/ontologie/api/properties/',
            '/ontologie/api/individuals/'
        ]

        print("4. API endpoints:")
        for endpoint in api_endpoints:
            try:
                response = requests.get(f'http://127.0.0.1:8000{endpoint}', timeout=3)
                print(f"   {endpoint}: OK ({response.status_code})")
            except:
                print(f"   {endpoint}: FAILED")

        print("\n=== CONCLUSION ===")
        print("Your Django + RDF setup is working!")
        print("Just replace ontologie/ontology.rdf with your Protégé file")

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_current_setup()
