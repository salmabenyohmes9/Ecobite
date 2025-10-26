#!/usr/bin/env python
"""
Test script to verify RDF database integration
"""

import os
import sys
import django
import requests
import json

# Setup Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

def test_rdf_database():
    """Test the RDF database functionality"""
    print("=== TESTING RDF DATABASE INTEGRATION ===")

    # Test 1: Check RDF file exists and has content
    rdf_file = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
    if os.path.exists(rdf_file):
        file_size = os.path.getsize(rdf_file)
        print(f"SUCCESS: RDF file exists, size: {file_size} bytes")
    else:
        print("ERROR: RDF file not found")
        return False

    # Test 2: Test SPARQL endpoint
    print("\nTesting SPARQL endpoint...")
    try:
        # Simple query to count individuals
        query = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT (COUNT(?individu) AS ?count)
        WHERE {
            ?individu rdf:type ?type .
            ?type rdfs:subClassOf* ecobite:Individu .
        }
        """

        # Use the SPARQL endpoint
        endpoint_url = "http://127.0.0.1:8000/ontologie/sparql/endpoint/"

        response = requests.post(endpoint_url, data={
            'query': query,
            'format': 'json'
        })

        if response.status_code == 200:
            result = response.json()
            count = result['results']['bindings'][0]['count']['value']
            print(f"SUCCESS: SPARQL endpoint working, found {count} individuals")
        else:
            print(f"ERROR: SPARQL endpoint returned {response.status_code}")
            print(response.text)
            return False

    except Exception as e:
        print(f"ERROR: Failed to test SPARQL endpoint: {e}")
        return False

    # Test 3: Test API endpoints
    print("\nTesting API endpoints...")

    # Test individuals API
    try:
        api_url = "http://127.0.0.1:8000/ontologie/api/individuals/"
        response = requests.get(api_url)

        if response.status_code == 200:
            individuals = response.json()
            print(f"SUCCESS: API individuals endpoint working, found {len(individuals)} individuals")
        else:
            print(f"ERROR: API individuals endpoint returned {response.status_code}")
    except Exception as e:
        print(f"ERROR: Failed to test API endpoint: {e}")

    # Test 4: Test predefined queries
    print("\nTesting predefined queries...")
    try:
        queries_url = "http://127.0.0.1:8000/ontologie/predefined-queries/"
        response = requests.get(queries_url)

        if response.status_code == 200:
            queries = response.json()
            print(f"SUCCESS: Predefined queries endpoint working, found {len(queries)} query types")
            for query_name, query_data in queries.items():
                print(f"  - {query_data['title']}: {query_data['description']}")
        else:
            print(f"ERROR: Predefined queries endpoint returned {response.status_code}")
    except Exception as e:
        print(f"ERROR: Failed to test predefined queries: {e}")

    return True

def test_sample_sparql_queries():
    """Test some sample SPARQL queries"""
    print("\n=== TESTING SAMPLE SPARQL QUERIES ===")

    queries_to_test = [
        {
            'name': 'Count all individuals',
            'query': """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            SELECT (COUNT(?s) AS ?count) WHERE { ?s rdf:type ?o }
            """
        },
        {
            'name': 'List all food items',
            'query': """
            PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?aliment ?nom ?calories
            WHERE {
                ?aliment rdf:type ?type .
                ?type rdfs:subClassOf* ecobite:Aliment .
                ?aliment rdfs:label ?nom .
                OPTIONAL { ?aliment ecobite:caloriesAliment ?calories . }
            }
            ORDER BY ?nom
            """
        }
    ]

    endpoint_url = "http://127.0.0.1:8000/ontologie/sparql/endpoint/"

    for test_query in queries_to_test:
        print(f"\nTesting: {test_query['name']}")
        try:
            response = requests.post(endpoint_url, data={
                'query': test_query['query'],
                'format': 'json'
            })

            if response.status_code == 200:
                result = response.json()
                count = len(result['results']['bindings'])
                print(f"SUCCESS: Query returned {count} results")
            else:
                print(f"ERROR: Query failed with status {response.status_code}")
        except Exception as e:
            print(f"ERROR: Query failed: {e}")

if __name__ == "__main__":
    print("Testing RDF database integration...")

    if test_rdf_database():
        print("\nRDF database integration test completed successfully!")
        test_sample_sparql_queries()
        print("\nAll tests completed!")
    else:
        print("\nRDF database integration test failed!")
        sys.exit(1)
