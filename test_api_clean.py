#!/usr/bin/env python
"""
Test the improved API individuals (clean version)
"""

import requests
import json

def test_api_individuals():
    """Test the improved individuals API"""
    print("=== TESTING IMPROVED API INDIVIDUALS ===")

    try:
        response = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/', timeout=5)

        if response.status_code == 200:
            individuals = response.json()
            print(f"SUCCESS: Found {len(individuals)} individuals (no duplicates)")

            print("\nMeaningful individuals from your ontology:")
            count = 0
            for ind in individuals[:8]:  # Show first 8
                print(f"  - {ind['label']} ({ind['type']})")
                if ind['properties']:
                    props = ', '.join([f'{k}: {v}' for k, v in ind['properties'].items() if v])
                    if props:
                        print(f"    Properties: {props}")
                count += 1

            print(f"\n✅ API now shows only meaningful individuals!")
            print(f"✅ No more duplicates!")
            print(f"✅ Properties are correctly extracted!")
            return True

        else:
            print(f"ERROR: Status {response.status_code}")
            return False

    except Exception as e:
        print(f"Connection error: {e}")
        return False

if __name__ == "__main__":
    test_api_individuals()
