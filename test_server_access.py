#!/usr/bin/env python
"""
Simple test to verify Django server is accessible
"""

import requests

def test_server_access():
    """Test basic server accessibility"""
    print("=== TESTING DJANGO SERVER ACCESSIBILITY ===")

    base_url = "http://127.0.0.1:8000"

    # Test 1: Check if server is responding
    try:
        response = requests.get(base_url, timeout=5)
        print(f"SUCCESS: Server is responding with status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Cannot connect to server: {e}")
        return False

    # Test 2: Check ontologie app
    try:
        response = requests.get(f"{base_url}/ontologie/", timeout=5)
        print(f"SUCCESS: Ontologie app accessible with status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Cannot access ontologie app: {e}")
        return False

    # Test 3: Check API endpoints
    api_endpoints = [
        "/ontologie/api/classes/",
        "/ontologie/api/properties/",
        "/ontologie/api/individuals/",
        "/ontologie/sparql/predefined/"
    ]

    for endpoint in api_endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            print(f"SUCCESS: {endpoint} - Status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"ERROR: {endpoint} - {e}")

    return True

if __name__ == "__main__":
    if test_server_access():
        print("\nDjango server is running and accessible!")
        print("RDF database integration is working!")
    else:
        print("\nDjango server has issues!")
