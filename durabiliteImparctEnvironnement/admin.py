from django.contrib import admin
from .models import EmpreinteCarbone, Saisonnalite, DurabiliteLifestyle, ChoixAlimentSaison

@admin.register(EmpreinteCarbone)
class EmpreinteCarboneAdmin(admin.ModelAdmin):
    list_display = ['id', 'aliment', 'valeur', 'description']
    list_filter = ['valeur']
    search_fields = ['aliment__nom', 'description']
    raw_id_fields = ['aliment']
    list_editable = ['valeur']

@admin.register(Saisonnalite)
class SaisonnaliteAdmin(admin.ModelAdmin):
    list_display = ['id', 'aliment', 'saison', 'mois_debut', 'mois_fin']
    list_filter = ['saison']
    search_fields = ['aliment__nom']
    raw_id_fields = ['aliment']

@admin.register(DurabiliteLifestyle)
class DurabiliteLifestyleAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'description']
    search_fields = ['nom', 'description']

@admin.register(ChoixAlimentSaison)
class ChoixAlimentSaisonAdmin(admin.ModelAdmin):
    list_display = ['id', 'durabilite_lifestyle', 'aliment', 'priorite']
    list_filter = ['durabilite_lifestyle', 'priorite']
    search_fields = ['durabilite_lifestyle__nom', 'aliment__nom']
    raw_id_fields = ['durabilite_lifestyle', 'aliment']