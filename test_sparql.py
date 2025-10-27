# Script de test pour l'endpoint SPARQL

import requests
import json

def test_sparql_endpoint():
    """Test de l'endpoint SPARQL"""

    # URL de l'endpoint
    endpoint_url = "http://127.0.0.1:8000/ontologie/sparql/endpoint/"

    # Requête SPARQL de test
    test_query = """
    SELECT ?individu ?nom ?imc
    WHERE {
        ?individu rdf:type :Individu .
        ?individu :poids ?poids .
        ?individu :taille ?taille .
        ?individu rdfs:label ?nom .
        BIND ((?poids / ((?taille/100)^2)) AS ?imc)
        FILTER (?imc > 20)
    }
    ORDER BY DESC(?imc)
    LIMIT 5
    """

    # Préparer la requête
    payload = {
        'query': test_query,
        'format': 'json'
    }

    try:
        # Envoyer la requête POST
        response = requests.post(endpoint_url, data=payload)

        if response.status_code == 200:
            results = response.json()
            print("✅ Endpoint SPARQL fonctionnel !")
            print(f"Résultats trouvés: {len(results.get('results', {}).get('bindings', []))}")

            # Afficher les résultats
            for binding in results.get('results', {}).get('bindings', []):
                nom = binding.get('nom', {}).get('value', 'N/A')
                imc = binding.get('imc', {}).get('value', 'N/A')
                print(f"  - {nom}: IMC = {imc}")
        else:
            print(f"❌ Erreur HTTP: {response.status_code}")
            print(response.text)

    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de connexion: {e}")

if __name__ == "__main__":
    print("🧪 Test de l'endpoint SPARQL...")
    test_sparql_endpoint()
