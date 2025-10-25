from django.db import models
from django.contrib.auth.models import User
from userprofil.models import Individu, NiveauPhysique, RoutineQuotidienne, HistoriqueProgres
from ActivityExercice.models import TypeExercice, ActiviteExercice
from AlimentationNutrition.models import Aliment, NutrimentEssentiel, RegimeAlimentaire, EquilibreNutritif
from durabiliteImparctEnvironnement.models import EmpreinteCarbone, Saisonnalite, DurabiliteLifestyle
from RecommandationScore.models import PlanExercice, PlanNutritionnel, PlanDurable, RecommandationHybride, ScoreBienEtre

class OntologieConcept(models.Model):
    """Modèle générique pour représenter les concepts de l'ontologie"""
    uri = models.CharField(max_length=255, unique=True, help_text="URI du concept dans l'ontologie")
    label = models.CharField(max_length=100, help_text="Label lisible du concept")
    comment = models.TextField(blank=True, help_text="Commentaire descriptif")
    rdf_type = models.CharField(max_length=50, help_text="Type RDF (Class, ObjectProperty, DatatypeProperty, etc.)")

    class Meta:
        abstract = True

class RDFClass(OntologieConcept):
    """Représente les classes RDF de l'ontologie"""
    parent_class = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.label

class RDFProperty(OntologieConcept):
    """Représente les propriétés RDF (ObjectProperty et DatatypeProperty)"""
    domain = models.ManyToManyField(RDFClass, related_name='properties_as_domain', blank=True)
    range = models.ManyToManyField(RDFClass, related_name='properties_as_range', blank=True)
    property_type = models.CharField(max_length=20, choices=[
        ('ObjectProperty', 'ObjectProperty'),
        ('DatatypeProperty', 'DatatypeProperty'),
    ])

    def __str__(self):
        return self.label

class RDFIndividual(OntologieConcept):
    """Représente les individus RDF (instances des classes)"""
    rdf_class = models.ForeignKey(RDFClass, on_delete=models.CASCADE)
    related_object_type = models.CharField(max_length=50, blank=True, help_text="Type de l'objet Django lié")
    related_object_id = models.PositiveIntegerField(null=True, blank=True, help_text="ID de l'objet Django lié")

    def __str__(self):
        return f"{self.label} ({self.rdf_class.label})"

class RDFTriple(models.Model):
    """Représente les triples RDF (sujet, prédicat, objet)"""
    subject = models.ForeignKey(RDFIndividual, on_delete=models.CASCADE, related_name='triples_as_subject')
    predicate = models.ForeignKey(RDFProperty, on_delete=models.CASCADE)
    object = models.CharField(max_length=255, help_text="Objet du triple (URI ou valeur littérale)")

    class Meta:
        unique_together = ['subject', 'predicate', 'object']

    def __str__(self):
        return f"{self.subject.label} --{self.predicate.label}--> {self.object}"

class OntologieMapping(models.Model):
    """Mapping entre les modèles Django et les concepts ontologiques"""
    django_model = models.CharField(max_length=50, help_text="Nom du modèle Django")
    django_field = models.CharField(max_length=50, blank=True, help_text="Champ du modèle Django")
    rdf_class = models.ForeignKey(RDFClass, on_delete=models.CASCADE)
    rdf_property = models.ForeignKey(RDFProperty, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        unique_together = ['django_model', 'django_field']

    def __str__(self):
        return f"{self.django_model}.{self.django_field} -> {self.rdf_class.label}"
