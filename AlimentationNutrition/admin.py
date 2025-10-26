from django.contrib import admin
from .models import NutrimentEssentiel, Aliment, RegimeAlimentaire, Alimentation, EquilibreNutritif

@admin.register(NutrimentEssentiel)
class NutrimentEssentielAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'type_nutriment', 'description']
    list_filter = ['type_nutriment']
    search_fields = ['nom', 'description']
    list_editable = ['nom', 'type_nutriment']

@admin.register(Aliment)
class AlimentAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'categorie', 'calories_aliment', 'proteines', 'glucides', 'lipides']
    list_filter = ['categorie']
    search_fields = ['nom']
    list_editable = ['nom', 'categorie', 'calories_aliment']
    filter_horizontal = ['nutriments']

@admin.register(RegimeAlimentaire)
class RegimeAlimentaireAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'type_regime', 'description']
    list_filter = ['type_regime']
    search_fields = ['nom', 'description']
    filter_horizontal = ['aliments_recommandes']

@admin.register(Alimentation)
class AlimentationAdmin(admin.ModelAdmin):
    list_display = ['id', 'individu', 'regime', 'date_debut', 'date_fin']
    list_filter = ['regime__type_regime', 'date_debut']
    search_fields = ['individu__nom', 'regime__nom']
    raw_id_fields = ['individu', 'regime']
    date_hierarchy = 'date_debut'

@admin.register(EquilibreNutritif)
class EquilibreNutritifAdmin(admin.ModelAdmin):
    list_display = ['id', 'alimentation', 'apport_energetique']
    search_fields = ['alimentation__individu__nom']
    raw_id_fields = ['alimentation']