from django.contrib import admin
from .models import TypeExercice, ActiviteExercice

@admin.register(TypeExercice)
class TypeExerciceAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom', 'type_exercice', 'description']
    list_filter = ['type_exercice']
    search_fields = ['nom', 'description']
    list_editable = ['nom', 'type_exercice']

@admin.register(ActiviteExercice)
class ActiviteExerciceAdmin(admin.ModelAdmin):
    list_display = ['id', 'individu', 'type_exercice', 'duree_exercice', 'intensite_exercice', 'calories_brulées', 'date']
    list_filter = ['intensite_exercice', 'type_exercice__type_exercice', 'date']
    search_fields = ['individu__nom', 'type_exercice__nom']
    raw_id_fields = ['individu', 'type_exercice']
    date_hierarchy = 'date'