"""
Custom RDF Database Backend for Django
"""

from django.db.backends.base.base import BaseDatabaseWrapper
from django.db.backends.base.client import BaseDatabaseClient
from django.db.backends.base.creation import BaseDatabaseCreation
from django.db.backends.base.introspection import BaseDatabaseIntrospection
from django.db.backends.base.operations import BaseDatabaseOperations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.backends.base.validation import BaseDatabaseValidation

import os
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
import tempfile


class DatabaseWrapper(BaseDatabaseWrapper):
    """RDF Database wrapper for Django"""

    vendor = 'rdf'
    display_name = 'RDF Graph Database'
    data_types = {
        'AutoField': 'integer',
        'BigAutoField': 'integer',
        'BinaryField': 'string',
        'BooleanField': 'boolean',
        'CharField': 'string',
        'CommaSeparatedIntegerField': 'string',
        'DateField': 'date',
        'DateTimeField': 'datetime',
        'DecimalField': 'decimal',
        'DurationField': 'string',
        'EmailField': 'string',
        'FileField': 'string',
        'FilePathField': 'string',
        'FloatField': 'float',
        'ImageField': 'string',
        'IntegerField': 'integer',
        'IPAddressField': 'string',
        'GenericIPAddressField': 'string',
        'NullBooleanField': 'boolean',
        'OneToOneField': 'uri',
        'PositiveBigIntegerField': 'integer',
        'PositiveIntegerField': 'integer',
        'PositiveSmallIntegerField': 'integer',
        'SlugField': 'string',
        'SmallAutoField': 'integer',
        'SmallIntegerField': 'integer',
        'TextField': 'string',
        'TimeField': 'time',
        'URLField': 'uri',
        'UUIDField': 'string',
        'ForeignKey': 'uri',
        'ManyToManyField': 'uri',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.graph = None
        self.namespace = None
        self._init_connection()

    def _init_connection(self):
        """Initialize RDF graph connection"""
        settings = self.settings_dict

        # Get RDF file path or create temporary one
        rdf_file = settings.get('RDF_FILE', None)
        if not rdf_file:
            # Create temporary file
            temp_dir = tempfile.gettempdir()
            rdf_file = os.path.join(temp_dir, 'django_rdf_graph.rdf')

        # Initialize RDF graph
        self.graph = Graph()
        self.graph.bind('ecobite', Namespace('http://example.org/ontologie_vie_durable#'))

        # Load existing RDF data if file exists
        if os.path.exists(rdf_file):
            try:
                self.graph.parse(rdf_file, format='xml')
            except Exception as e:
                print(f"Warning: Could not load RDF file {rdf_file}: {e}")

        # Save graph path for later use
        self.rdf_file = rdf_file

        # Set up namespace
        self.namespace = Namespace('http://example.org/ontologie_vie_durable#')

    def get_connection_params(self):
        """Get connection parameters"""
        return {
            'rdf_file': self.rdf_file,
            'graph': self.graph,
            'namespace': self.namespace,
        }

    def ensure_connection(self):
        """Ensure database connection"""
        if self.graph is None:
            self._init_connection()

    def close(self):
        """Close database connection"""
        if self.graph is not None:
            # Save graph to file
            try:
                self.graph.serialize(destination=self.rdf_file, format='xml')
            except Exception as e:
                print(f"Warning: Could not save RDF graph: {e}")
            self.graph = None

    def init_connection_state(self):
        """Initialize connection state"""
        pass

    def create_cursor(self):
        """Create a cursor (RDF query interface)"""
        return RDFCursor(self.graph, self.namespace)

    def is_usable(self):
        """Check if database is usable"""
        return self.graph is not None


class RDFCursor:
    """RDF Cursor for executing SPARQL queries"""

    def __init__(self, graph, namespace):
        self.graph = graph
        self.namespace = namespace
        self.results = None
        self.rowcount = 0

    def execute(self, query, params=None):
        """Execute a SPARQL query"""
        try:
            # Convert Django-style query to SPARQL
            sparql_query = self._convert_to_sparql(query, params)
            self.results = list(self.graph.query(sparql_query))
            self.rowcount = len(self.results)
        except Exception as e:
            raise Exception(f"SPARQL query failed: {e}")

    def _convert_to_sparql(self, django_query, params):
        """Convert Django query to SPARQL (simplified implementation)"""
        # This is a basic implementation - you might need more sophisticated conversion
        if django_query.strip().upper().startswith('SELECT'):
            return django_query.replace('ecobite:', str(self.namespace))
        return django_query

    def fetchone(self):
        """Fetch one result"""
        if self.results and len(self.results) > 0:
            return self.results.pop(0)
        return None

    def fetchmany(self, size=1):
        """Fetch multiple results"""
        results = []
        for i in range(size):
            row = self.fetchone()
            if row is None:
                break
            results.append(row)
        return results

    def fetchall(self):
        """Fetch all results"""
        if self.results is None:
            return []
        return list(self.results)

    def close(self):
        """Close cursor"""
        self.results = None


class DatabaseClient(BaseDatabaseClient):
    """RDF Database client"""
    executable_name = 'python'

    def runshell(self):
        """Run interactive shell"""
        print("RDF Database Shell - Use SPARQL queries")


class DatabaseCreation(BaseDatabaseCreation):
    """RDF Database creation"""

    def create_test_db(self, *args, **kwargs):
        """Create test database"""
        return self.connection.rdf_file

    def destroy_test_db(self, *args, **kwargs):
        """Destroy test database"""
        pass

    def sql_create_model(self, model, *args, **kwargs):
        """Generate SQL for model creation (not used in RDF)"""
        return []


class DatabaseIntrospection(BaseDatabaseIntrospection):
    """RDF Database introspection"""

    def get_table_list(self, cursor, **kwargs):
        """Get list of RDF classes"""
        query = """
        SELECT DISTINCT ?class WHERE {
            ?class rdf:type owl:Class .
        }
        """
        cursor.execute(query)
        return [{'name': str(row[0]).split('#')[-1], 'type': 't'} for row in cursor.fetchall()]

    def get_relations(self, cursor, table_name):
        """Get relationships for a class"""
        return []


class DatabaseOperations(BaseDatabaseOperations):
    """RDF Database operations"""

    def quote_name(self, name):
        """Quote a name"""
        return f"<{name}>"

    def sql_flush(self, style, tables, sequences, allow_cascade=False):
        """Flush database"""
        return []


class DatabaseSchemaEditor(BaseDatabaseSchemaEditor):
    """RDF Database schema editor"""

    def create_model(self, model):
        """Create RDF class for model"""
        pass

    def delete_model(self, model):
        """Delete RDF class"""
        pass


class DatabaseValidation(BaseDatabaseValidation):
    """RDF Database validation"""

    def validate_field(self, errors, opts, f):
        """Validate field"""
        pass
