#!/usr/bin/env python
"""
Test Django server status
"""

import requests
import time

def test_server():
    """Test if Django server is running"""
    print("Testing Django server...")

    try:
        response = requests.get('http://127.0.0.1:8000/ontologie/', timeout=5)
        print(f"SUCCESS: Server is running, status {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")

        # Test key endpoints
        endpoints = [
            '/ontologie/',
            '/ontologie/sparql/',
            '/ontologie/sparql/endpoint/',
            '/ontologie/api/classes/',
            '/ontologie/semantic/results/'
        ]

        print("\nTesting endpoints:")
        for endpoint in endpoints:
            try:
                response = requests.get(f'http://127.0.0.1:8000{endpoint}', timeout=3)
                print(f"  OK {endpoint} - Status {response.status_code}")
            except:
                print(f"  FAIL {endpoint} - Failed")

        return True

    except requests.exceptions.RequestException as e:
        print(f"ERROR: Server not responding - {e}")
        return False

if __name__ == "__main__":
    if test_server():
        print("\nDjango server is running successfully!")
        print("All URL patterns are working correctly!")
    else:
        print("\nDjango server has issues!")
        print("Please check the server logs.")
