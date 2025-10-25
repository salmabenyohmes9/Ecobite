from django import forms
from .models import ActiviteExercice, TypeExercice

class ActiviteExerciceForm(forms.ModelForm):
    class Meta:
        model = ActiviteExercice
        fields = '__all__'