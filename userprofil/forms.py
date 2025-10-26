from django import forms
from .models import Individu, NiveauPhysique, RoutineQuotidienne

class IndividuForm(forms.ModelForm):
    class Meta:
        model = Individu
        # Exclude the 'user' field: it will be set from request.user in the view
        fields = ['nom', 'age', 'poids', 'taille', 'sexe', 'objectif_sante', 'niveau_physique', 'routine_quotidienne']
        widgets = {
            'objectif_sante': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        # allow the view to pass a 'readonly_name' kwarg to disable editing the name field
        readonly_name = kwargs.pop('readonly_name', False)
        super().__init__(*args, **kwargs)
        if readonly_name and 'nom' in self.fields:
            self.fields['nom'].widget.attrs['readonly'] = True