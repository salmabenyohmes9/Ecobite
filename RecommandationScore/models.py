from django.db import models
from django.utils import timezone
from userprofil.models import Individu
from AlimentationNutrition.models import EquilibreNutritif
from durabiliteImparctEnvironnement.models import DurabiliteLifestyle

class ScoreBienEtre(models.Model):
    individu = models.OneToOneField(Individu, on_delete=models.CASCADE)
    score_physique = models.FloatField(help_text="Score sur 100")
    score_nutritionnel = models.FloatField(help_text="Score sur 100")
    date_calcul = models.DateTimeField(auto_now_add=True)
    
    @property
    def score_total(self):
        return (self.score_physique + self.score_nutritionnel) / 2
    
    def __str__(self):
        return f"Score {self.individu.nom}: {self.score_total}/100"

class PlanExercice(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    duree_semaine = models.IntegerField(help_text="Durée en semaines")
    niveau_physique_recommandé = models.CharField(max_length=20)
    
    def __str__(self):
        return self.nom

class PlanNutritionnel(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    objectif = models.CharField(max_length=100)
    apport_calorique_journalier = models.FloatField()
    
    def __str__(self):
        return self.nom

class PlanDurable(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    reduction_empreinte = models.FloatField(help_text="Réduction d'empreinte carbone en %")
    
    def __str__(self):
        return self.nom

class RecommandationHybride(models.Model):
    individu = models.ForeignKey(Individu, on_delete=models.CASCADE)
    plan_exercice = models.ForeignKey(PlanExercice, on_delete=models.CASCADE)
    plan_nutritionnel = models.ForeignKey(PlanNutritionnel, on_delete=models.CASCADE)
    plan_durable = models.ForeignKey(PlanDurable, on_delete=models.CASCADE)
    equilibre_nutritif = models.ForeignKey(EquilibreNutritif, on_delete=models.CASCADE)
    durabilite_lifestyle = models.ForeignKey(DurabiliteLifestyle, on_delete=models.CASCADE)
    date_recommandation = models.DateTimeField(auto_now_add=True)
    priorite = models.IntegerField(help_text="Priorité de la recommandation (1-10)")
    
    def __str__(self):
        return f"Recommandation pour {self.individu.nom}"

    @classmethod
    def generer_recommandation_automatique(cls, individu):
        """Générer automatiquement une recommandation personnalisée pour un individu"""
        from AlimentationNutrition.models import RegimeAlimentaire, EquilibreNutritif
        from durabiliteImparctEnvironnement.models import DurabiliteLifestyle

        # Sélectionner le meilleur plan d'exercice selon le niveau
        if individu.niveau_physique:
            niveau = individu.niveau_physique.niveau
            try:
                plan_exercice = PlanExercice.objects.filter(
                    niveau_physique_recommandé=niveau
                ).first()
                if not plan_exercice:
                    plan_exercice = PlanExercice.objects.first()
            except:
                plan_exercice = PlanExercice.objects.first()
        else:
            plan_exercice = PlanExercice.objects.first()

        # Sélectionner le meilleur plan nutritionnel selon l'IMC
        imc = individu.imc
        if imc < 18.5:
            type_regime_prefere = 'equilibre'
        elif imc < 25:
            type_regime_prefere = 'equilibre'
        elif imc < 30:
            type_regime_prefere = 'hyperproteine'
        else:
            type_regime_prefere = 'equilibre'

        try:
            plan_nutritionnel = PlanNutritionnel.objects.filter(
                objectif__icontains=type_regime_prefere
            ).first()
            if not plan_nutritionnel:
                plan_nutritionnel = PlanNutritionnel.objects.first()
        except:
            plan_nutritionnel = PlanNutritionnel.objects.first()

        # Créer ou récupérer un régime alimentaire
        regime, created = RegimeAlimentaire.objects.get_or_create(
            nom=f"Régime {type_regime_prefere} pour {individu.nom}",
            defaults={
                'type_regime': type_regime_prefere,
                'description': f'Régime {type_regime_prefere} personnalisé'
            }
        )

        # Sélectionner le plan durable avec la plus faible empreinte
        try:
            plan_durable = PlanDurable.objects.order_by('reduction_empreinte').first()
            if not plan_durable:
                plan_durable = PlanDurable.objects.first()
        except:
            plan_durable = PlanDurable.objects.first()

        # Créer l'équilibre nutritif
        equilibre_nutritif, created = EquilibreNutritif.objects.get_or_create(
            apport_energetique=2000,  # valeur par défaut
            defaults={
                'apport_quotidien_recommandé': 'Équilibre nutritionnel personnalisé',
                'apport_micro_nutriments': 'Tous les nutriments essentiels'
            }
        )

        # Lier à une alimentation
        alimentation, created = individu.alimentation_set.get_or_create(
            regime=regime,
            defaults={'date_debut': timezone.now().date()}
        )

        if not alimentation.equilibrenutritif_set.exists():
            equilibre_nutritif.alimentation = alimentation
            equilibre_nutritif.save()

        # Sélectionner le style de vie durable
        try:
            lifestyle = DurabiliteLifestyle.objects.first()
        except:
            lifestyle = None

        # Calculer la priorité (1-10)
        priorite = 5  # priorité moyenne par défaut
        if imc > 25:
            priorite += 2  # priorité plus élevée si surpoids
        if individu.age > 50:
            priorite += 1  # priorité légèrement plus élevée pour les seniors

        # Créer la recommandation hybride
        recommandation, created = cls.objects.get_or_create(
            individu=individu,
            plan_exercice=plan_exercice,
            plan_nutritionnel=plan_nutritionnel,
            plan_durable=plan_durable,
            equilibre_nutritif=equilibre_nutritif,
            durabilite_lifestyle=lifestyle,
            defaults={'priorite': min(10, priorite)}
        )

        return recommandation