#!/usr/bin/env python
"""
Test final API fix
"""

import time
import requests

def test_final():
    """Test final de l'API"""
    print('Attente du serveur Django...')
    time.sleep(2)

    try:
        response = requests.get('http://127.0.0.1:8000/ontologie/api/individuals/', timeout=5)
        print('API Status:', response.status_code)

        if response.status_code == 200:
            individuals = response.json()
            print('Found', len(individuals), 'individuals')
            if individuals:
                ind = individuals[0]
                print('Sample:', ind['label'], '(' + ind['type'] + ')')
                print('API fonctionne correctement!')
        else:
            print('Error response:', response.text[:100])

    except Exception as e:
        print('Connection error:', str(e))

if __name__ == "__main__":
    test_final()
