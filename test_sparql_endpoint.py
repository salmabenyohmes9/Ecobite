#!/usr/bin/env python
"""
Test SPARQL endpoint with proper queries
"""

import requests
import json

def test_sparql_endpoint():
    """Test the SPARQL endpoint with valid queries"""
    print("=== TESTING SPARQL ENDPOINT ===")

    base_url = "http://127.0.0.1:8000/ontologie/sparql/endpoint/"

    # Test 1: Empty query (should return error)
    print("\n1. Testing empty query...")
    try:
        response = requests.get(base_url)
        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        if 'application/json' in response.headers.get('content-type', ''):
            result = response.json()
            print("SUCCESS: Proper error message for empty query")
            print(f"Error: {result.get('error')}")
        else:
            print(f"Response is not JSON: {response.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")

    # Test 2: Valid SPARQL query via GET
    print("\n2. Testing valid SPARQL query via GET...")
    query = "SELECT ?s ?p ?o WHERE { ?s ?p ?o } LIMIT 5"

    try:
        response = requests.get(base_url, params={'query': query, 'format': 'json'})
        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        if 'application/json' in response.headers.get('content-type', ''):
            result = response.json()
            bindings = result.get('results', {}).get('bindings', [])
            print(f"SUCCESS: Query returned {len(bindings)} results")
            if bindings:
                print(f"First result: {bindings[0]}")
        else:
            print(f"Response is not JSON: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

    # Test 3: Valid SPARQL query via POST
    print("\n3. Testing valid SPARQL query via POST...")
    try:
        response = requests.post(base_url, data={'query': query, 'format': 'json'})
        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        if 'application/json' in response.headers.get('content-type', ''):
            result = response.json()
            bindings = result.get('results', {}).get('bindings', [])
            print(f"SUCCESS: POST query returned {len(bindings)} results")
        else:
            print(f"Response is not JSON: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

    # Test 4: Test with predefined queries endpoint
    print("\n4. Testing predefined queries...")
    try:
        predefined_url = "http://127.0.0.1:8000/ontologie/sparql/predefined/"
        response = requests.get(predefined_url)
        print(f"Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        if 'application/json' in response.headers.get('content-type', ''):
            result = response.json()
            print(f"SUCCESS: Found {len(result)} predefined queries")
            for query_name, query_data in list(result.items())[:2]:
                print(f"  - {query_name}: {query_data['title']}")
        else:
            print(f"Response is not JSON: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_sparql_endpoint()
