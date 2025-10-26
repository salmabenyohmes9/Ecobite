from django.db import models
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD
import os

# RDF Graph setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RDF_FILE = os.path.join(BASE_DIR, 'ontologie', 'ontology.rdf')  # Use the ontologie directory file

# Initialize RDF graph
rdf_graph = Graph()
rdf_graph.bind('ecobite', Namespace('http://example.org/ontologie_vie_durable#'))

# Load existing RDF data
if os.path.exists(RDF_FILE):
    try:
        rdf_graph.parse(RDF_FILE, format='xml')
        print(f"SUCCESS: Loaded RDF database with {len(rdf_graph)} triples")
    except Exception as e:
        print(f"Warning: Could not load RDF file: {e}")

# Namespace
ECOBITE = Namespace('http://example.org/ontologie_vie_durable#')


class RDFModel:
    """Base class for RDF-based models"""

    def __init__(self, uri=None):
        self.uri = uri
        self._data = {}

    def save(self):
        """Save instance to RDF graph"""
        if not self.uri:
            # Generate new URI
            self.uri = URIRef(f"{ECOBITE}{self.__class__.__name__.lower()}_{id(self)}")

        # Add type
        rdf_graph.add((self.uri, RDF.type, self.get_rdf_class()))

        # Add properties
        self.add_rdf_properties()

        # Save graph
        rdf_graph.serialize(destination=RDF_FILE, format='xml')

    def delete(self):
        """Delete instance from RDF graph"""
        if self.uri:
            # Remove all triples with this URI as subject
            for s, p, o in list(rdf_graph.triples((self.uri, None, None))):
                rdf_graph.remove((s, p, o))
            self.uri = None

    def get_rdf_class(self):
        """Return the RDF class for this model"""
        class_map = {
            'Individu': ECOBITE.Individu,
            'Aliment': ECOBITE.Aliment,
            'TypeExercice': ECOBITE.TypeExercice,
            'RecommandationHybride': ECOBITE.RecommandationHybride,
        }
        return class_map.get(self.__class__.__name__, ECOBITE.Individu)

    def add_rdf_properties(self):
        """Add model properties to RDF graph"""
        pass

    @classmethod
    def get_all(cls):
        """Get all instances of this class"""
        instances = []
        rdf_class = cls().get_rdf_class()

        for subject in rdf_graph.subjects(RDF.type, rdf_class):
            instance = cls()
            instance.uri = subject
            instance.load_from_rdf()
            instances.append(instance)

        return instances

    def load_from_rdf(self):
        """Load instance data from RDF graph"""
        if not self.uri:
            return

        # Load basic properties
        for predicate, obj in rdf_graph.predicate_objects(self.uri):
            self._data[str(predicate).split('#')[-1]] = obj


class Individu(RDFModel):
    """RDF-based Individu model"""

    def __init__(self, uri=None):
        super().__init__(uri)
        self.nom = ""
        self.prenom = ""
        self.age = 0
        self.poids = 0.0
        self.taille = 0.0
        self.sexe = ""
        self.objectif_sante = ""

    def add_rdf_properties(self):
        """Add Individu properties to RDF"""
        if self.nom:
            rdf_graph.add((self.uri, RDFS.label, Literal(f"{self.prenom} {self.nom}")))
        if self.age:
            rdf_graph.add((self.uri, ECOBITE.âge, Literal(self.age, datatype=XSD.integer)))
        if self.poids:
            rdf_graph.add((self.uri, ECOBITE.poids, Literal(self.poids, datatype=XSD.float)))
        if self.taille:
            rdf_graph.add((self.uri, ECOBITE.taille, Literal(self.taille, datatype=XSD.float)))
        if self.sexe:
            rdf_graph.add((self.uri, ECOBITE.sexe, Literal(self.sexe, datatype=XSD.string)))
        if self.objectif_sante:
            rdf_graph.add((self.uri, ECOBITE.objectifSanté, Literal(self.objectif_sante, datatype=XSD.string)))

    def load_from_rdf(self):
        """Load from RDF"""
        super().load_from_rdf()

        # Extract data from RDF
        label = str(list(rdf_graph.objects(self.uri, RDFS.label))[0]) if list(rdf_graph.objects(self.uri, RDFS.label)) else ""
        if label:
            parts = label.split()
            self.prenom = parts[0] if parts else ""
            self.nom = " ".join(parts[1:]) if len(parts) > 1 else ""

        self.age = int(list(rdf_graph.objects(self.uri, ECOBITE.âge))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.âge)) else 0
        self.poids = float(list(rdf_graph.objects(self.uri, ECOBITE.poids))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.poids)) else 0.0
        self.taille = float(list(rdf_graph.objects(self.uri, ECOBITE.taille))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.taille)) else 0.0
        self.sexe = str(list(rdf_graph.objects(self.uri, ECOBITE.sexe))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.sexe)) else ""
        self.objectif_sante = str(list(rdf_graph.objects(self.uri, ECOBITE.objectifSanté))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.objectifSanté)) else ""


class Aliment(RDFModel):
    """RDF-based Aliment model"""

    def __init__(self, uri=None):
        super().__init__(uri)
        self.nom = ""
        self.calories = 0.0
        self.proteines = 0.0
        self.glucides = 0.0
        self.lipides = 0.0

    def add_rdf_properties(self):
        """Add Aliment properties to RDF"""
        if self.nom:
            rdf_graph.add((self.uri, RDFS.label, Literal(self.nom)))
        if self.calories:
            rdf_graph.add((self.uri, ECOBITE.caloriesAliment, Literal(self.calories, datatype=XSD.float)))
        if self.proteines:
            rdf_graph.add((self.uri, ECOBITE.protéines, Literal(self.proteines, datatype=XSD.float)))
        if self.glucides:
            rdf_graph.add((self.uri, ECOBITE.glucides, Literal(self.glucides, datatype=XSD.float)))
        if self.lipides:
            rdf_graph.add((self.uri, ECOBITE.lipides, Literal(self.lipides, datatype=XSD.float)))

    def load_from_rdf(self):
        """Load from RDF"""
        super().load_from_rdf()

        self.nom = str(list(rdf_graph.objects(self.uri, RDFS.label))[0]) if list(rdf_graph.objects(self.uri, RDFS.label)) else ""
        self.calories = float(list(rdf_graph.objects(self.uri, ECOBITE.caloriesAliment))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.caloriesAliment)) else 0.0
        self.proteines = float(list(rdf_graph.objects(self.uri, ECOBITE.protéines))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.protéines)) else 0.0
        self.glucides = float(list(rdf_graph.objects(self.uri, ECOBITE.glucides))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.glucides)) else 0.0
        self.lipides = float(list(rdf_graph.objects(self.uri, ECOBITE.lipides))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.lipides)) else 0.0


class TypeExercice(RDFModel):
    """RDF-based TypeExercice model"""

    def __init__(self, uri=None):
        super().__init__(uri)
        self.nom = ""
        self.duree = 0
        self.calories_brulees = 0.0
        self.intensite = ""
        self.individu_uri = None

    def add_rdf_properties(self):
        """Add TypeExercice properties to RDF"""
        if self.nom:
            rdf_graph.add((self.uri, RDFS.label, Literal(self.nom)))
        if self.duree:
            rdf_graph.add((self.uri, ECOBITE.duréeExercice, Literal(self.duree, datatype=XSD.integer)))
        if self.calories_brulees:
            rdf_graph.add((self.uri, ECOBITE.caloriesBrûlées, Literal(self.calories_brulees, datatype=XSD.float)))
        if self.intensite:
            rdf_graph.add((self.uri, ECOBITE.intensitéExercice, Literal(self.intensite, datatype=XSD.string)))
        if self.individu_uri:
            rdf_graph.add((self.uri, ECOBITE.effectue, self.individu_uri))

    def load_from_rdf(self):
        """Load from RDF"""
        super().load_from_rdf()

        self.nom = str(list(rdf_graph.objects(self.uri, RDFS.label))[0]) if list(rdf_graph.objects(self.uri, RDFS.label)) else ""
        self.duree = int(list(rdf_graph.objects(self.uri, ECOBITE.duréeExercice))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.duréeExercice)) else 0
        self.calories_brulees = float(list(rdf_graph.objects(self.uri, ECOBITE.caloriesBrûlées))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.caloriesBrûlées)) else 0.0
        self.intensite = str(list(rdf_graph.objects(self.uri, ECOBITE.intensitéExercice))[0]) if list(rdf_graph.objects(self.uri, ECOBITE.intensitéExercice)) else ""
        self.individu_uri = list(rdf_graph.objects(self.uri, ECOBITE.effectue))[:1] if list(rdf_graph.objects(self.uri, ECOBITE.effectue)) else None


class RecommandationHybride(RDFModel):
    """RDF-based RecommandationHybride model"""

    def __init__(self, uri=None):
        super().__init__(uri)
        self.nom = ""
        self.type_recommandation = ""
        self.individu_uri = None

    def add_rdf_properties(self):
        """Add RecommandationHybride properties to RDF"""
        if self.nom:
            rdf_graph.add((self.uri, RDFS.label, Literal(self.nom)))
        if self.individu_uri:
            rdf_graph.add((self.uri, ECOBITE.reçoit, self.individu_uri))

    def load_from_rdf(self):
        """Load from RDF"""
        super().load_from_rdf()

        self.nom = str(list(rdf_graph.objects(self.uri, RDFS.label))[0]) if list(rdf_graph.objects(self.uri, RDFS.label)) else ""
        self.individu_uri = list(rdf_graph.objects(self.uri, ECOBITE.reçoit))[:1] if list(rdf_graph.objects(self.uri, ECOBITE.reçoit)) else None


# Django admin models for basic functionality
class OntologieConcept(models.Model):
    """Modèle générique pour représenter les concepts de l'ontologie (for admin)"""
    uri = models.CharField(max_length=255, unique=True, help_text="URI du concept dans l'ontologie")
    label = models.CharField(max_length=100, help_text="Label lisible du concept")
    comment = models.TextField(blank=True, help_text="Commentaire descriptif")
    rdf_type = models.CharField(max_length=50, help_text="Type RDF (Class, ObjectProperty, DatatypeProperty, etc.)")

    class Meta:
        abstract = True

class RDFClass(OntologieConcept):
    """Représente les classes RDF de l'ontologie (for admin)"""
    parent_class = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.label
