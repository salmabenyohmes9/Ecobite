from django import forms
from .models import Aliment, RegimeAlimentaire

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