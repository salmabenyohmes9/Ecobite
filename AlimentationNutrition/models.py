from django.db import models
from userprofil.models import Individu

class NutrimentEssentiel(models.Model):
    TYPE_NUTRIMENT = [
        ('glucide', 'Glucide'),
        ('lipide', 'Lipide'),
        ('mineral', 'Minéral'),
        ('proteine', 'Protéine'),
        ('vitamine', 'Vitamine'),
    ]
    
    nom = models.CharField(max_length=50)
    type_nutriment = models.CharField(max_length=20, choices=TYPE_NUTRIMENT)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.nom} ({self.get_type_nutriment_display()})"


class Aliment(models.Model):
    CATEGORIE_CHOICES = [
        ('cereale', 'Céréale'),
        ('fruit', 'Fruit'),
        ('legume', 'Légume'),
        ('produit_laitier', 'Produit Laitier'),
        ('viande_poisson', 'Viande et Poisson'),
        ('autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=100)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    calories_aliment = models.FloatField()
    proteines = models.FloatField(help_text="g pour 100g")
    glucides = models.FloatField(help_text="g pour 100g")
    lipides = models.FloatField(help_text="g pour 100g")
    nutriments = models.ManyToManyField(NutrimentEssentiel, blank=True)
    
    def __str__(self):
        return self.nom

    @property
    def score_nutritionnel(self):
        """Calcul du score nutritionnel selon la méthode Nutri-Score simplifiée"""
        score = 0

        # Points positifs (max 10)
        # Protéines (0-5 points)
        if self.proteines >= 8:
            score += 5
        elif self.proteines >= 4:
            score += 3
        elif self.proteines >= 1.6:
            score += 1

        # Fibres/glucides complexes (0-5 points)
        # Simplifié : légumes et fruits obtiennent plus de points
        if self.categorie in ['legume', 'fruit']:
            score += 5
        elif self.categorie in ['cereale']:
            score += 3

        # Points négatifs (max -10)
        # Calories (0 à -4 points)
        if self.calories_aliment > 800:
            score -= 4
        elif self.calories_aliment > 400:
            score -= 2

        # Sucres (0 à -3 points) - approximation basée sur glucides totaux
        if self.glucides > 45:
            score -= 3
        elif self.glucides > 22.5:
            score -= 2
        elif self.glucides > 9:
            score -= 1

        # Acides gras saturés (0 à -3 points) - approximation basée sur lipides
        if self.lipides > 10:
            score -= 3
        elif self.lipides > 5:
            score -= 2
        elif self.lipides > 1:
            score -= 1

        return max(0, min(100, score * 5))  # Conversion en score sur 100


class RegimeAlimentaire(models.Model):
    TYPE_REGIME = [
        ('hyperproteine', 'Régime Hyperprotéiné'),
        ('vegan', 'Régime Vegan'),
        ('vegetarien', 'Régime Végétarien'),
        ('equilibre', 'Régime Equilibré'),
    ]
    
    nom = models.CharField(max_length=50)
    type_regime = models.CharField(max_length=20, choices=TYPE_REGIME)
    description = models.TextField()
    aliments_recommandes = models.ManyToManyField(Aliment)
    
    def __str__(self):
        return self.nom


class Alimentation(models.Model):
    individu = models.ForeignKey(Individu, on_delete=models.CASCADE)
    regime = models.ForeignKey(RegimeAlimentaire, on_delete=models.CASCADE)
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.individu.nom} - {self.regime.nom}"

    @property
    def score_nutritionnel_moyen(self):
        """Calcul du score nutritionnel moyen basé sur les aliments du régime"""
        if self.regime.aliments_recommandes.exists():
            scores = [aliment.score_nutritionnel for aliment in self.regime.aliments_recommandes.all()]
            return sum(scores) / len(scores) if scores else 0
        return 0

    def get_carences_nutritionnelles(self):
        """Détection des carences nutritionnelles potentielles"""
        carences = []

        # Vérifier les apports en nutriments essentiels
        nutriments_regime = set()
        for aliment in self.regime.aliments_recommandes.all():
            nutriments_regime.update(aliment.nutriments.values_list('type_nutriment', flat=True))

        # Nutriments essentiels requis
        nutriments_requis = ['proteine', 'glucide', 'lipide', 'vitamine', 'mineral']

        for nutriment in nutriments_requis:
            if nutriment not in nutriments_regime:
                carences.append(nutriment)

        return carences


class EquilibreNutritif(models.Model):
    alimentation = models.OneToOneField(Alimentation, on_delete=models.CASCADE)
    apport_quotidien_recommandé = models.TextField(help_text="Recommandations nutritionnelles quotidiennes")
    apport_micro_nutriments = models.TextField()
    apport_energetique = models.FloatField(help_text="Apport énergétique en kcal")
    
    def __str__(self):
        return f"Équilibre nutritif - {self.alimentation.individu.nom}"


# ===== NOUVEAUX MODELES POUR LA DURABILITE =====

class DurabilitéLifestyle(models.Model):
    """Modèle pour gérer les aspects de durabilité lifestyle"""
    TYPE_DURABILITE = [
        ('aliments_saison', 'Aliments de Saison'),
        ('faible_empreinte', 'Faible Empreinte Carbone'),
        ('local', 'Produits Locaux'),
        ('bio', 'Produits Bio'),
        ('transport_ecolo', 'Transport Écologique'),
        ('energie_renouvelable', 'Énergie Renouvelable'),
    ]
    
    SAISON_CHOICES = [
        ('printemps', 'Printemps'),
        ('ete', 'Été'),
        ('automne', 'Automne'),
        ('hiver', 'Hiver'),
        ('toute_annee', 'Toute l\'année'),
    ]
    
    nom = models.CharField(max_length=100, verbose_name="Nom")
    type_durabilite = models.CharField(
        max_length=25, 
        choices=TYPE_DURABILITE,
        verbose_name="Type de durabilité"
    )
    empreinte_carbone = models.FloatField(
        help_text="En kg CO2 équivalent",
        verbose_name="Empreinte carbone"
    )
    saisonnalite = models.CharField(
        max_length=20, 
        choices=SAISON_CHOICES,
        verbose_name="Saisonnalité"
    )
    description = models.TextField(blank=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nom} ({self.get_type_durabilite_display()})"
    
    class Meta:
        verbose_name = "Durabilité Lifestyle"
        verbose_name_plural = "Durabilités Lifestyle"
        ordering = ['nom']


class RoutineQuotidienne(models.Model):
    """Modèle pour gérer les routines quotidiennes de durabilité"""
    FREQUENCE_CHOICES = [
        ('quotidienne', 'Quotidienne'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('occasionnelle', 'Occasionnelle'),
        ('mensuelle', 'Mensuelle'),
    ]
    
    JOUR_SEMAINE = [
        ('lundi', 'Lundi'),
        ('mardi', 'Mardi'),
        ('mercredi', 'Mercredi'),
        ('jeudi', 'Jeudi'),
        ('vendredi', 'Vendredi'),
        ('samedi', 'Samedi'),
        ('dimanche', 'Dimanche'),
        ('tous_jours', 'Tous les jours'),
    ]
    
    nom = models.CharField(max_length=100, verbose_name="Nom de la routine")
    frequence = models.CharField(
        max_length=20, 
        choices=FREQUENCE_CHOICES,
        verbose_name="Fréquence"
    )
    jour_semaine = models.CharField(
        max_length=20, 
        choices=JOUR_SEMAINE, 
        blank=True,
        verbose_name="Jour de la semaine"
    )
    duree = models.IntegerField(
        help_text="Durée en minutes",
        verbose_name="Durée"
    )
    description = models.TextField(verbose_name="Description")
    
    # RELATION AVEC DurabilitéLifestyle
    durabilite = models.ForeignKey(
        DurabilitéLifestyle, 
        on_delete=models.CASCADE,           # Si on supprime la durabilité, ses routines sont supprimées
        related_name='routines',           # Permet: durabilite.routines.all()
        verbose_name="Durabilité associée"
    )
    
    actif = models.BooleanField(default=True, verbose_name="Activé")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.nom} ({self.get_frequence_display()})"
    
    class Meta:
        verbose_name = "Routine Quotidienne"
        verbose_name_plural = "Routines Quotidiennes"
        ordering = ['frequence', 'nom']