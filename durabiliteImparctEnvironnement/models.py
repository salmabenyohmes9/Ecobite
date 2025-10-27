from django.db import models
from AlimentationNutrition.models import Aliment

class EmpreinteCarbone(models.Model):
    aliment = models.OneToOneField(Aliment, on_delete=models.CASCADE)
    valeur = models.FloatField(help_text="Empreinte carbone en kg CO2/kg")
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"Empreinte {self.aliment.nom}: {self.valeur} kg CO2/kg"

    @property
    def score_durabilite(self):
        """Score de durabilité inversé (plus l'empreinte est faible, meilleur est le score)"""
        # Conversion inverse : empreinte faible = score élevé
        if self.valeur <= 1:
            return 100  # Très durable
        elif self.valeur <= 5:
            return 80   # Durable
        elif self.valeur <= 15:
            return 60   # Moyennement durable
        elif self.valeur <= 30:
            return 40   # Peu durable
        else:
            return 20   # Pas durable

class Saisonnalite(models.Model):
    SAISON_CHOICES = [
        ('printemps', 'Printemps'),
        ('ete', 'Été'),
        ('automne', 'Automne'),
        ('hiver', 'Hiver'),
        ('toute_annee', 'Toute l\'année'),
    ]
    
    aliment = models.ForeignKey(Aliment, on_delete=models.CASCADE)
    saison = models.CharField(max_length=20, choices=SAISON_CHOICES)
    mois_debut = models.IntegerField(help_text="Mois de début (1-12)")
    mois_fin = models.IntegerField(help_text="Mois de fin (1-12)")
    
    def __str__(self):
        return f"{self.aliment.nom} - {self.get_saison_display()}"

class DurabiliteLifestyle(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    aliments_saison = models.ManyToManyField(Aliment, through='ChoixAlimentSaison')
    
    def __str__(self):
        return self.nom

    @property
    def empreinte_carbone_moyenne(self):
        """Calcul de l'empreinte carbone moyenne des aliments de ce style de vie"""
        try:
            from AlimentationNutrition.models import RegimeAlimentaire
            # Trouver les régimes qui utilisent ces aliments durables
            empreintes = []
            for aliment in self.aliments_saison.all():
                try:
                    empreinte = EmpreinteCarbone.objects.get(aliment=aliment)
                    empreintes.append(empreinte.valeur)
                except EmpreinteCarbone.DoesNotExist:
                    continue

            return sum(empreintes) / len(empreintes) if empreintes else 0
        except ImportError:
            return 0

    def get_aliments_saisonniers_actuels(self, mois_actuel=None):
        """Récupérer les aliments de saison pour le mois actuel"""
        if mois_actuel is None:
            from datetime import datetime
            mois_actuel = datetime.now().month

        return self.aliments_saison.filter(
            saisonnalite__mois_debut__lte=mois_actuel,
            saisonnalite__mois_fin__gte=mois_actuel
        ).distinct()

class ChoixAlimentSaison(models.Model):
    durabilite_lifestyle = models.ForeignKey(DurabiliteLifestyle, on_delete=models.CASCADE)
    aliment = models.ForeignKey(Aliment, on_delete=models.CASCADE)
    priorite = models.IntegerField(help_text="Priorité dans les recommandations (1-10)")
    
    class Meta:
        unique_together = ['durabilite_lifestyle', 'aliment']