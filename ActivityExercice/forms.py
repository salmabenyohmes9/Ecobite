from django import forms
from .models import ActiviteExercice, TypeExercice

class ActiviteExerciceForm(forms.ModelForm):
    class Meta:
        model = ActiviteExercice
        fields = '__all__'


class ActiviteExerciceUserForm(forms.ModelForm):
    """Form used when a regular user creates an activity: exclude the individu field (will be set from request.user)."""
    class Meta:
        model = ActiviteExercice
        exclude = ['individu']