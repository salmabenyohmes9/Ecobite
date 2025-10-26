#!/usr/bin/env python
"""
RDF Graph management utilities for the ontology
"""

from rdflib import Graph, URIRef, Literal, Namespace, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD
import os
import json
from typing import Dict, List, Optional, Any
from .models import rdf_graph, ECOBITE


class OntologyGraphManager:
    """Manager class for RDF graph operations"""

    def __init__(self, rdf_file_path: str = None):
        """Initialize with RDF file path"""
        self.rdf_file = rdf_file_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'ecobites_data.rdf'
        )
        self.graph = Graph()
        self._load_graph()

    def _load_graph(self):
        """Load RDF graph from file"""
        if os.path.exists(self.rdf_file):
            try:
                self.graph.parse(self.rdf_file, format='xml')
                print(f"Loaded RDF graph with {len(self.graph)} triples")
            except Exception as e:
                print(f"Warning: Could not load RDF file: {e}")
        else:
            print(f"RDF file not found: {self.rdf_file}")

    def save_graph(self):
        """Save current graph to RDF file"""
        try:
            self.graph.serialize(destination=self.rdf_file, format='xml')
            print(f"Saved RDF graph with {len(self.graph)} triples")
            return True
        except Exception as e:
            print(f"Error saving RDF graph: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the RDF graph"""
        stats = {
            'total_triples': len(self.graph),
            'classes': len(list(self.graph.subjects(RDF.type, OWL.Class))),
            'object_properties': len(list(self.graph.subjects(RDF.type, OWL.ObjectProperty))),
            'datatype_properties': len(list(self.graph.subjects(RDF.type, OWL.DatatypeProperty))),
            'individuals': 0,
            'namespaces': {}
        }

        # Count individuals (anything that's not a class or property)
        all_subjects = set()
        classes_and_props = set(self.graph.subjects(RDF.type, OWL.Class)) | \
                           set(self.graph.subjects(RDF.type, OWL.ObjectProperty)) | \
                           set(self.graph.subjects(RDF.type, OWL.DatatypeProperty))

        for s, p, o in self.graph:
            all_subjects.add(s)
            all_subjects.add(o)

        stats['individuals'] = len(all_subjects - classes_and_props)

        # Count namespaces
        for prefix, namespace in self.graph.namespaces():
            stats['namespaces'][prefix] = str(namespace)

        return stats

    def execute_sparql(self, query: str, format_type: str = 'json') -> Dict[str, Any]:
        """Execute SPARQL query and return formatted results"""
        try:
            results = list(self.graph.query(query))

            if format_type == 'json':
                return self._format_results_as_json(results)
            elif format_type == 'table':
                return self._format_results_as_table(results)
            else:
                return {'results': results, 'format': 'raw'}

        except Exception as e:
            return {'error': str(e)}

    def _format_results_as_json(self, results) -> Dict[str, Any]:
        """Format SPARQL results as JSON"""
        if not results:
            return {'results': [], 'variables': [], 'count': 0}

        # Get variables from first result
        variables = []
        if hasattr(results[0], 'vars'):
            variables = [str(v) for v in results[0].vars]

        # Convert results to bindings format
        bindings = []
        for row in results:
            binding = {}
            if hasattr(row, '__iter__') and not isinstance(row, str):
                # Handle tuple-like results
                if hasattr(row, 'vars'):
                    # SPARQL ResultRow format
                    for var in row.vars:
                        value = getattr(row, var)
                        if isinstance(value, URIRef):
                            binding[str(var)] = {
                                'type': 'uri',
                                'value': str(value)
                            }
                        else:
                            binding[str(var)] = {
                                'type': 'literal',
                                'value': str(value)
                            }
                else:
                    # Tuple format
                    for i, value in enumerate(row):
                        var_name = variables[i] if i < len(variables) else f'var{i}'
                        if isinstance(value, URIRef):
                            binding[var_name] = {
                                'type': 'uri',
                                'value': str(value)
                            }
                        else:
                            binding[var_name] = {
                                'type': 'literal',
                                'value': str(value)
                            }
            else:
                # Single value
                binding['result'] = {
                    'type': 'literal',
                    'value': str(row)
                }
            bindings.append(binding)

        return {
            'head': {'vars': variables},
            'results': {'bindings': bindings},
            'count': len(bindings)
        }

    def _format_results_as_table(self, results) -> List[Dict[str, str]]:
        """Format SPARQL results as table data"""
        if not results:
            return []

        formatted_results = []
        variables = []

        # Get variables from first result
        if hasattr(results[0], 'vars'):
            variables = [str(v) for v in results[0].vars]

        for row in results:
            row_data = {}
            if hasattr(row, '__iter__') and not isinstance(row, str):
                if hasattr(row, 'vars'):
                    # SPARQL ResultRow format
                    for var in row.vars:
                        value = getattr(row, var)
                        if isinstance(value, URIRef):
                            row_data[str(var)] = f"URI: {str(value).split('#')[-1]}"
                        else:
                            row_data[str(var)] = str(value)
                else:
                    # Tuple format
                    for i, value in enumerate(row):
                        var_name = variables[i] if i < len(variables) else f'var{i}'
                        if isinstance(value, URIRef):
                            row_data[var_name] = f"URI: {str(value).split('#')[-1]}"
                        else:
                            row_data[var_name] = str(value)
            else:
                # Single value
                row_data['result'] = str(row)
            formatted_results.append(row_data)

        return formatted_results

    def add_individual(self, individual_data: Dict[str, Any]) -> bool:
        """Add a new individual to the graph"""
        try:
            # Generate URI for the individual
            individual_uri = URIRef(f"{ECOBITE}{individual_data.get('type', 'Individual')}_{len(self.graph) + 1}")

            # Add type
            type_uri = ECOBITE[individual_data.get('type', 'Individual')]
            self.graph.add((individual_uri, RDF.type, type_uri))

            # Add label
            if 'label' in individual_data:
                self.graph.add((individual_uri, RDFS.label, Literal(individual_data['label'])))

            # Add properties
            for prop, value in individual_data.get('properties', {}).items():
                prop_uri = ECOBITE[prop]
                if isinstance(value, str):
                    self.graph.add((individual_uri, prop_uri, Literal(value, datatype=XSD.string)))
                elif isinstance(value, int):
                    self.graph.add((individual_uri, prop_uri, Literal(value, datatype=XSD.integer)))
                elif isinstance(value, float):
                    self.graph.add((individual_uri, prop_uri, Literal(value, datatype=XSD.float)))
                elif isinstance(value, URIRef):
                    self.graph.add((individual_uri, prop_uri, value))

            self.save_graph()
            return True

        except Exception as e:
            print(f"Error adding individual: {e}")
            return False

    def update_individual(self, individual_uri: str, updates: Dict[str, Any]) -> bool:
        """Update an existing individual"""
        try:
            uri = URIRef(individual_uri)

            # Remove existing properties (except type and label)
            properties_to_remove = []
            for s, p, o in self.graph:
                if s == uri and p not in [RDF.type, RDFS.label]:
                    properties_to_remove.append((s, p, o))

            for triple in properties_to_remove:
                self.graph.remove(triple)

            # Add new properties
            for prop, value in updates.get('properties', {}).items():
                prop_uri = ECOBITE[prop]
                if isinstance(value, str):
                    self.graph.add((uri, prop_uri, Literal(value, datatype=XSD.string)))
                elif isinstance(value, int):
                    self.graph.add((uri, prop_uri, Literal(value, datatype=XSD.integer)))
                elif isinstance(value, float):
                    self.graph.add((uri, prop_uri, Literal(value, datatype=XSD.float)))
                elif isinstance(value, URIRef):
                    self.graph.add((uri, prop_uri, value))

            # Update label if provided
            if 'label' in updates:
                # Remove existing label
                for s, p, o in list(self.graph.triples((uri, RDFS.label, None))):
                    self.graph.remove((s, p, o))
                # Add new label
                self.graph.add((uri, RDFS.label, Literal(updates['label'])))

            self.save_graph()
            return True

        except Exception as e:
            print(f"Error updating individual: {e}")
            return False

    def delete_individual(self, individual_uri: str) -> bool:
        """Delete an individual and all its properties"""
        try:
            uri = URIRef(individual_uri)

            # Remove all triples where this URI is the subject
            triples_to_remove = list(self.graph.triples((uri, None, None)))
            for triple in triples_to_remove:
                self.graph.remove(triple)

            # Also remove triples where this URI is the object (for relationships)
            triples_to_remove = list(self.graph.triples((None, None, uri)))
            for triple in triples_to_remove:
                self.graph.remove(triple)

            self.save_graph()
            return True

        except Exception as e:
            print(f"Error deleting individual: {e}")
            return False

    def search_individuals(self, search_term: str, search_type: str = 'label') -> List[Dict[str, Any]]:
        """Search for individuals by label or other criteria"""
        results = []

        if search_type == 'label':
            for individual in self.graph.subjects(RDF.type, None):
                labels = list(self.graph.objects(individual, RDFS.label))
                for label in labels:
                    if search_term.lower() in str(label).lower():
                        individual_type = list(self.graph.objects(individual, RDF.type))[0]
                        results.append({
                            'uri': str(individual),
                            'label': str(label),
                            'type': str(individual_type).split('#')[-1]
                        })

        return results

    def get_class_hierarchy(self) -> Dict[str, Any]:
        """Get the class hierarchy as a nested structure"""
        hierarchy = {}

        def build_hierarchy(class_uri, depth=0):
            if depth > 5:  # Prevent infinite recursion
                return None

            class_label = str(list(self.graph.objects(class_uri, RDFS.label))[0]) if list(self.graph.objects(class_uri, RDFS.label)) else str(class_uri).split('#')[-1]
            class_comment = str(list(self.graph.objects(class_uri, RDFS.comment))[0]) if list(self.graph.objects(class_uri, RDFS.comment)) else ""

            node = {
                'uri': str(class_uri),
                'label': class_label,
                'comment': class_comment,
                'subclasses': []
            }

            # Find subclasses
            for subclass in self.graph.subjects(RDFS.subClassOf, class_uri):
                if subclass != class_uri:  # Avoid self-references
                    subclass_node = build_hierarchy(subclass, depth + 1)
                    if subclass_node:
                        node['subclasses'].append(subclass_node)

            return node

        # Start with top-level classes (those not subclass of anything)
        top_classes = []
        all_classes = set(self.graph.subjects(RDF.type, OWL.Class))

        for class_uri in all_classes:
            superclasses = list(self.graph.objects(class_uri, RDFS.subClassOf))
            if not superclasses or all(sc == class_uri for sc in superclasses):
                class_node = build_hierarchy(class_uri)
                if class_node:
                    top_classes.append(class_node)

        return {
            'hierarchy': top_classes,
            'total_classes': len(all_classes)
        }

    def validate_ontology(self) -> Dict[str, Any]:
        """Validate the ontology for consistency issues"""
        issues = {
            'errors': [],
            'warnings': [],
            'info': []
        }

        # Check for classes without labels
        for class_uri in self.graph.subjects(RDF.type, OWL.Class):
            labels = list(self.graph.objects(class_uri, RDFS.label))
            if not labels:
                issues['warnings'].append(f"Class {class_uri} has no label")

        # Check for properties without domains or ranges
        for prop_uri in self.graph.subjects(RDF.type, OWL.ObjectProperty):
            domains = list(self.graph.objects(prop_uri, RDFS.domain))
            ranges = list(self.graph.objects(prop_uri, RDFS.range))

            if not domains:
                issues['warnings'].append(f"ObjectProperty {prop_uri} has no domain")
            if not ranges:
                issues['warnings'].append(f"ObjectProperty {prop_uri} has no range")

        # Check for individuals without types
        for individual in self.graph.subjects(RDF.type, None):
            types = list(self.graph.objects(individual, RDF.type))
            if not types:
                issues['errors'].append(f"Individual {individual} has no type")

        return issues


# Global instance for easy access
graph_manager = OntologyGraphManager()
