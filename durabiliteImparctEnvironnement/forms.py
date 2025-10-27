from django import forms
from .models import EmpreinteCarbone, Saisonnalite

class EmpreinteCarboneForm(forms.ModelForm):
    class Meta:
        model = EmpreinteCarbone
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class SaisonnaliteForm(forms.ModelForm):
    class Meta:
        model = Saisonnalite
        fields = '__all__'