#!/usr/bin/env python
"""
Test API after fix
"""

import requests

def test_api():
    """Test the API after fixing the ValueError"""
    try:
        response = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/', timeout=5)

        print(f'API Status: {response.status_code}')

        if response.status_code == 200:
            individuals = response.json()
            print(f'Found {len(individuals)} individuals')
            if individuals:
                ind = individuals[0]
                print(f'Sample: {ind["label"]} ({ind["type"]})')
                if ind['properties']:
                    props = list(ind['properties'].keys())[:3]
                    print(f'Properties: {props}')
            print('SUCCESS: API is working!')
        else:
            print(f'Error: {response.text[:200]}')

    except Exception as e:
        print(f'Connection error: {e}')

if __name__ == "__main__":
    test_api()
