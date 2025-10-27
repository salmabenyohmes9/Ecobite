#!/usr/bin/env python3
"""
Add individuals with higher IMC for testing
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph, ECOBITE
from rdflib import URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

def add_high_imc_individuals():
    """Add individuals with IMC > 25 for testing"""
    print("=== Adding individuals with higher IMC ===")
    
    # Jean - 35 ans, 90kg, 175cm (IMC = 29.4 - Surpoids)
    jean_uri = URIRef('http://example.org/ontologie_vie_durable#Jean')
    rdf_graph.add((jean_uri, RDF.type, ECOBITE.Homme))
    rdf_graph.add((jean_uri, RDFS.label, Literal('Jean Dubois')))
    rdf_graph.add((jean_uri, ECOBITE.âge, Literal(35, datatype=XSD.integer)))
    rdf_graph.add((jean_uri, ECOBITE.poids, Literal(90.0, datatype=XSD.float)))
    rdf_graph.add((jean_uri, ECOBITE.taille, Literal(175.0, datatype=XSD.float)))
    rdf_graph.add((jean_uri, ECOBITE.sexe, Literal('M', datatype=XSD.string)))
    
    # Amélie - 29 ans, 75kg, 160cm (IMC = 29.3 - Surpoids)
    amelie_uri = URIRef('http://example.org/ontologie_vie_durable#Amelie')
    rdf_graph.add((amelie_uri, RDF.type, ECOBITE.Femme))
    rdf_graph.add((amelie_uri, RDFS.label, Literal('Amélie Bernard')))
    rdf_graph.add((amelie_uri, ECOBITE.âge, Literal(29, datatype=XSD.integer)))
    rdf_graph.add((amelie_uri, ECOBITE.poids, Literal(75.0, datatype=XSD.float)))
    rdf_graph.add((amelie_uri, ECOBITE.taille, Literal(160.0, datatype=XSD.float)))
    rdf_graph.add((amelie_uri, ECOBITE.sexe, Literal('F', datatype=XSD.string)))
    
    # Robert - 45 ans, 110kg, 180cm (IMC = 34.0 - Obésité)
    robert_uri = URIRef('http://example.org/ontologie_vie_durable#Robert')
    rdf_graph.add((robert_uri, RDF.type, ECOBITE.Homme))
    rdf_graph.add((robert_uri, RDFS.label, Literal('Robert Moreau')))
    rdf_graph.add((robert_uri, ECOBITE.âge, Literal(45, datatype=XSD.integer)))
    rdf_graph.add((robert_uri, ECOBITE.poids, Literal(110.0, datatype=XSD.float)))
    rdf_graph.add((robert_uri, ECOBITE.taille, Literal(180.0, datatype=XSD.float)))
    rdf_graph.add((robert_uri, ECOBITE.sexe, Literal('M', datatype=XSD.string)))
    
    # Save the updated graph
    rdf_file = 'c:/Users/maram/django/Ecobite2/ontologie/ontology.rdf'
    rdf_graph.serialize(destination=rdf_file, format='xml')
    print(f"Added 3 individuals with higher IMC and saved to {rdf_file}")

def test_high_imc_query():
    """Test query for individuals with IMC > 25"""
    print("\n=== Testing High IMC Query ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    
    SELECT ?individu ?nom ?poids ?taille
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        OPTIONAL { ?individu rdfs:label ?nom . }
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
    }
    ORDER BY ?nom
    """
    
    results = list(rdf_graph.query(query))
    print(f"All individuals: {len(results)}")
    
    high_imc_count = 0
    for row in results:
        individu, nom, poids, taille = row
        poids_val = float(poids)
        taille_val = float(taille)
        imc = poids_val / ((taille_val / 100) ** 2)
        nom_str = str(nom) if nom else str(individu).split('#')[-1]
        
        if imc > 25:
            high_imc_count += 1
            print(f"  ✅ {nom_str}: IMC={imc:.1f} (Poids={poids_val}kg, Taille={taille_val}cm)")
        else:
            print(f"  ❌ {nom_str}: IMC={imc:.1f} (Poids={poids_val}kg, Taille={taille_val}cm)")
    
    print(f"\nIndividuals with IMC > 25: {high_imc_count}/{len(results)}")

if __name__ == '__main__':
    add_high_imc_individuals()
    test_high_imc_query()
