from django.contrib import admin
from .models import NiveauPhysique, RoutineQuotidienne, Individu

@admin.register(NiveauPhysique)
class NiveauPhysiqueAdmin(admin.ModelAdmin):
    list_display = ['id', 'niveau']
    list_filter = ['niveau']
    search_fields = ['niveau']

@admin.register(RoutineQuotidienne)
class RoutineQuotidienneAdmin(admin.ModelAdmin):
    list_display = ['id', 'frequence', 'frequence_habitude']
    list_filter = ['frequence']
    search_fields = ['frequence']

@admin.register(Individu)
class IndividuAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'age', 'poids', 'taille', 'sexe', 'niveau_physique', 'objectif_sante']
    list_filter = ['sexe', 'niveau_physique']
    search_fields = ['nom', 'user__username', 'objectif_sante']
    raw_id_fields = ['user', 'niveau_physique', 'routine_quotidienne']