from django.contrib import admin
from .models import ScoreBienEtre, PlanExercice, PlanNutritionnel, PlanDurable, RecommandationHybride

@admin.register(ScoreBienEtre)
class ScoreBienEtreAdmin(admin.ModelAdmin):
    list_display = ['id', 'individu', 'score_physique', 'score_nutritionnel', 'score_total', 'date_calcul']
    list_filter = ['date_calcul']
    search_fields = ['individu__nom']
    raw_id_fields = ['individu']
    readonly_fields = ['score_total']
    date_hierarchy = 'date_calcul'

@admin.register(PlanExercice)
class PlanExerciceAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'duree_semaine', 'niveau_physique_recommandé']
    search_fields = ['nom', 'description']
    list_editable = ['nom', 'duree_semaine']

@admin.register(PlanNutritionnel)
class PlanNutritionnelAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'objectif', 'apport_calorique_journalier']
    search_fields = ['nom', 'objectif']
    list_editable = ['nom', 'objectif']

@admin.register(PlanDurable)
class PlanDurableAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'reduction_empreinte']
    search_fields = ['nom', 'description']
    list_editable = ['nom', 'reduction_empreinte']

@admin.register(RecommandationHybride)
class RecommandationHybrideAdmin(admin.ModelAdmin):
    list_display = ['id', 'individu', 'plan_exercice', 'plan_nutritionnel', 'plan_durable', 'priorite', 'date_recommandation']
    list_filter = ['priorite', 'date_recommandation']
    search_fields = ['individu__nom']
    raw_id_fields = ['individu', 'plan_exercice', 'plan_nutritionnel', 'plan_durable', 'equilibre_nutritif', 'durabilite_lifestyle']
    date_hierarchy = 'date_recommandation'