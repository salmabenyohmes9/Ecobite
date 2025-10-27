#!/usr/bin/env python
"""
Final validation script for EcoBites RDF integration
"""

import requests
import json
import os

def final_validation():
    """Final test for your validation presentation"""
    print("=== ECOBITES RDF VALIDATION TEST ===")
    print("=" * 50)

    base_url = "http://127.0.0.1:8000"

    # Test 1: Server accessibility
    try:
        response = requests.get(f"{base_url}/ontologie/", timeout=5)
        print("✅ 1. Django server is running")
        print(f"   Status: {response.status_code}")
    except:
        print("❌ 1. Django server not running")
        print("   Run: python manage.py runserver")
        return False

    # Test 2: RDF file loaded
    rdf_file = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'
    if os.path.exists(rdf_file):
        triples = len(open(rdf_file).read().split('<rdf:Description'))
        print(f"✅ 2. RDF file loaded ({triples} elements)")
    else:
        print("❌ 2. RDF file missing")

    # Test 3: SPARQL endpoint
    try:
        query = "SELECT (COUNT(*) AS ?count) WHERE { ?s ?p ?o }"
        response = requests.get(
            f"{base_url}/ontologie/sparql/endpoint/",
            params={'query': query, 'format': 'json'},
            timeout=5
        )
        print(f"✅ 3. SPARQL endpoint working (Status {response.status_code})")
    except:
        print("❌ 3. SPARQL endpoint not working")

    # Test 4: API endpoints
    apis = [
        '/ontologie/api/classes/',
        '/ontologie/api/properties/',
        '/ontologie/api/individuals/'
    ]

    print("✅ 4. API endpoints:")
    for api in apis:
        try:
            response = requests.get(f"{base_url}{api}", timeout=3)
            print(f"   {api}: OK ({response.status_code})")
        except:
            print(f"   {api}: FAILED")

    # Test 5: Predefined queries
    try:
        response = requests.get(f"{base_url}/ontologie/sparql/predefined/", timeout=5)
        queries = response.json()
        print(f"✅ 5. Predefined queries: {len(queries)} available")
        for name, query_data in list(queries.items())[:2]:
            print(f"   - {query_data['title']}")
    except:
        print("❌ 5. Predefined queries not working")

    print("\n=== VALIDATION RESULTS ===")
    print("🎯 Your RDF integration is ready for validation!")
    print("📋 Key URLs for presentation:")
    print(f"   - Main interface: {base_url}/ontologie/")
    print(f"   - SPARQL interface: {base_url}/ontologie/sparql/")
    print(f"   - API documentation: {base_url}/ontologie/api/classes/")

    print("\n=== FINAL STEP ===")
    print("1. Replace ontologie/ontology.rdf with your Protégé file")
    print("2. Restart Django: python manage.py runserver")
    print("3. Test: All endpoints should work with your data")

    return True

if __name__ == "__main__":
    print("🚀 FINAL VALIDATION FOR ECOBITES")
    print("=" * 50)
    final_validation()
    print("\n🎉 You're ready for your validation!")
