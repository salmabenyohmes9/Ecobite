#!/usr/bin/env python
"""
Check RDF individuals and their properties
"""

from rdflib import Graph, URIRef, RDF, RDFS
import os

def check_individuals():
    """Check all individuals and their properties in the RDF"""
    rdf_file = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'
    if os.path.exists(rdf_file):
        graph = Graph()
        graph.parse(rdf_file, format='xml')

        print('Checking all individuals and their properties:')

        # Find all individuals
        individuals = {}
        for s, p, o in graph:
            if str(p) == 'http://www.w3.org/1999/02/22-rdf-syntax-ns#type':
                if 'Individu' in str(o) or 'Homme' in str(o) or 'Femme' in str(o):
                    if str(s) not in individuals:
                        individuals[str(s)] = {'types': [], 'properties': []}
                    individuals[str(s)]['types'].append(str(o))

        # Get properties for each individual
        for individual_uri, data in individuals.items():
            print(f'\\n{individual_uri}:')
            print(f'  Types: {data["types"]}')

            # Get all properties for this individual
            props = []
            for s, p, o in graph:
                if s == URIRef(individual_uri):
                    if 'example.org' in str(p):  # Only our custom properties
                        props.append(f'{str(p).split("#")[-1]} -> {str(o)}')

            if props:
                print(f'  Properties: {props}')
            else:
                print('  Properties: None')

if __name__ == "__main__":
    check_individuals()
