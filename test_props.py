#!/usr/bin/env python
"""
Test API individuals properties
"""

import requests
import json

def test_properties():
    """Test the API to see properties"""
    try:
        response = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/', timeout=5)

        if response.status_code == 200:
            individuals = response.json()
            print(f"Found {len(individuals)} individuals")

            for ind in individuals:
                print(f"{ind['label']} ({ind['type']}): {ind['properties']}")

        else:
            print(f"Error: {response.status_code}")

    except Exception as e:
        print(f"Error: {e}")

test_properties()
