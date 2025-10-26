from django.db import models
from userprofil.models import Individu

class TypeExercice(models.Model):
    TYPE_CHOICES = [
        ('cardio', 'Cardio'),
        ('musculation', 'Musculation'),
        ('yoga', 'Yoga'),
        ('sport_co', 'Sport collectif'),
        ('autre', 'Autre'),
    ]
    nom = models.CharField(max_length=50)
    type_exercice = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom

class ActiviteExercice(models.Model):
    INTENSITE_CHOICES = [
        ('faible', 'Faible'),
        ('moderee', 'Modérée'),
        ('intense', 'Intense'),
    ]
    
    individu = models.ForeignKey(Individu, on_delete=models.CASCADE)
    type_exercice = models.ForeignKey(TypeExercice, on_delete=models.CASCADE)
    duree_exercice = models.IntegerField(help_text="Durée en minutes")
    intensite_exercice = models.CharField(max_length=20, choices=INTENSITE_CHOICES)
    calories_brulées = models.FloatField()
    date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.individu.nom} - {self.type_exercice.nom}"