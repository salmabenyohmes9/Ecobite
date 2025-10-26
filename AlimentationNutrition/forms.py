from django import forms
from .models import Aliment, RegimeAlimentaire, DurabilitéLifestyle, RoutineQuotidienne, EquilibreNutritif

class AlimentForm(forms.ModelForm):
    class Meta:
        model = Aliment
        fields = '__all__'
        widgets = {
            'nutriments': forms.CheckboxSelectMultiple,
        }

class RegimeAlimentaireForm(forms.ModelForm):
    class Meta:
        model = RegimeAlimentaire
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'aliments_recommandes': forms.CheckboxSelectMultiple,
        }

class DurabilitéLifestyleForm(forms.ModelForm):
    class Meta:
        model = DurabilitéLifestyle
        fields = '__all__'
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Pommes bio locales'}),
            'type_durabilite': forms.Select(attrs={'class': 'form-select'}),
            'empreinte_carbone': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '0.5'}),
            'saisonnalite': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description optionnelle...'}),
        }

class RoutineQuotidienneForm(forms.ModelForm):
    class Meta:
        model = RoutineQuotidienne
        fields = '__all__'
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Tri des déchets'}),
            'frequence': forms.Select(attrs={'class': 'form-select'}),
            'jour_semaine': forms.Select(attrs={'class': 'form-select'}),
            'duree': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '30'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description de la routine...'}),
            'durabilite': forms.Select(attrs={'class': 'form-select'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class EquilibreNutritifForm(forms.ModelForm):
    class Meta:
        model = EquilibreNutritif
        fields = '__all__'
        widgets = {
            'alimentation': forms.Select(attrs={'class': 'form-select'}),
            'apport_quotidien_recommandé': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Recommandations nutritionnelles quotidiennes...'}),
            'apport_micro_nutriments': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Apports en micronutriments...'}),
            'apport_energetique': forms.NumberInput(attrs={'class': 'form-control', 'step': '50', 'placeholder': '2000'}),
        }