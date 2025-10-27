from django import forms
from .models import ScoreBienEtre, RecommandationHybride

class ScoreBienEtreForm(forms.ModelForm):
    class Meta:
        model = ScoreBienEtre
        fields = '__all__'

class RecommandationHybrideForm(forms.ModelForm):
    class Meta:
        model = RecommandationHybride
        fields = '__all__'