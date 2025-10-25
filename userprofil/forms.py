from django import forms
from .models import Individu, NiveauPhysique, RoutineQuotidienne

class IndividuForm(forms.ModelForm):
    class Meta:
        model = Individu
        fields = '__all__'
        widgets = {
            'objectif_sante': forms.Textarea(attrs={'rows': 3}),
        }