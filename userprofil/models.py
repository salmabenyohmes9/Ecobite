from django.db import models
from django.contrib.auth.models import User

class NiveauPhysique(models.Model):
    NIVEAU_CHOICES = [
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('avance', 'Avancé'),
    ]
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES)
    
    def __str__(self):
        return self.get_niveau_display()

class RoutineQuotidienne(models.Model):
    FREQUENCE_CHOICES = [
        ('quotidienne', 'Quotidienne'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('occasionnelle', 'Occasionnelle'),
    ]
    frequence = models.CharField(max_length=20, choices=FREQUENCE_CHOICES)
    frequence_habitude = models.IntegerField(help_text="Nombre de fois par période")
    
    def __str__(self):
        return self.get_frequence_display()

class Individu(models.Model):
    SEXE_CHOICES = [
        ('homme', 'Homme'),
        ('femme', 'Femme'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nom = models.CharField(max_length=100)
    age = models.IntegerField()
    poids = models.FloatField(help_text="Poids en kg")
    taille = models.FloatField(help_text="Taille en cm")
    sexe = models.CharField(max_length=10, choices=SEXE_CHOICES)
    objectif_sante = models.TextField(help_text="Objectifs de santé personnels")
    niveau_physique = models.ForeignKey(NiveauPhysique, on_delete=models.SET_NULL, null=True)
    routine_quotidienne = models.ForeignKey(RoutineQuotidienne, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return f"{self.nom} ({self.user.username})"

    @property
    def imc(self):
        """Calcul de l'Indice de Masse Corporelle"""
        if self.taille > 0:
            return round(self.poids / ((self.taille / 100) ** 2), 2)
        return 0

    @property
    def categorie_imc(self):
        """Catégorie de l'IMC selon les standards OMS"""
        imc = self.imc
        if imc < 18.5:
            return 'Maigreur'
        elif 18.5 <= imc < 25:
            return 'Normal'
        elif 25 <= imc < 30:
            return 'Surpoids'
        else:
            return 'Obésité'

    @property
    def score_bien_etre_global(self):
        """Score de bien-être global basé sur l'activité et la nutrition"""
        try:
            from RecommandationScore.models import ScoreBienEtre
            score = ScoreBienEtre.objects.filter(individu=self).first()
            if score:
                return score.score_total
        except:
            pass
        return 0

class HistoriqueProgres(models.Model):
    TYPE_PROGRES = [
        ('poids', 'Poids'),
        ('imc', 'IMC'),
        ('score_physique', 'Score Physique'),
        ('score_nutritionnel', 'Score Nutritionnel'),
        ('score_bien_etre', 'Score Bien-être'),
    ]

    individu = models.ForeignKey(Individu, on_delete=models.CASCADE)
    type_progres = models.CharField(max_length=20, choices=TYPE_PROGRES)
    valeur = models.FloatField()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.individu.nom} - {self.get_type_progres_display()}: {self.valeur}"