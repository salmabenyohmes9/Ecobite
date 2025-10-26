#!/usr/bin/env python
"""
Configuration pour utiliser le fichier RDF comme base de données
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from rdflib import Graph
from ontologie.views import create_rdf_graph

def setup_rdf_database():
    """Configure l'utilisation du fichier RDF comme base de données"""

    print("=== CONFIGURATION RDF DATABASE ===")

    # 1. Générer le fichier RDF
    print("1. Generation du fichier RDF...")
    graph = create_rdf_graph()

    # Sauvegarder le fichier RDF
    rdf_file = 'c:\\Users\\maram\\django\\ecobite\\ecobites_data.rdf'
    graph.serialize(destination=rdf_file, format='xml')
    print(f"SUCCES: Fichier RDF sauvegarde: {rdf_file}")

    # 2. Tester le chargement depuis le fichier
    print("\n2. Test de chargement depuis le fichier...")
    loaded_graph = Graph()
    loaded_graph.parse(rdf_file, format='xml')
    print(f"SUCCES: Triples charges: {len(loaded_graph)}")

    # 3. Tester une requête SPARQL depuis le fichier
    print("\n3. Test requete SPARQL depuis le fichier...")

    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type <http://example.org/ontologie_vie_durable#Individu> .
        ?individu rdfs:label ?nom .
        ?individu <http://example.org/ontologie_vie_durable#poids> ?poids .
        ?individu <http://example.org/ontologie_vie_durable#taille> ?taille .
    }
    ORDER BY ?nom
    """

    results = loaded_graph.query(query)
    print(f"SUCCES: Resultats: {len(results)} individus trouves")

    for row in results:
        imc = (float(row[2]) / (float(row[3]) / 100) ** 2)
        print(f"  - {row[1]}: IMC {imc:.1f}")

    return True

if __name__ == "__main__":
    print("Configuration pour utiliser le fichier RDF comme base de donnees...")
    success = setup_rdf_database()

    if success:
        print("\nSUCCES: Configuration RDF Database reussie!")
        print("Le fichier RDF peut maintenant etre utilise comme base de donnees.")
    else:
        print("\nERREUR: Echec de la configuration RDF Database.")
