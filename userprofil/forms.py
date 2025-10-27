from django import forms
from django.contrib.auth.models import User
from .models import Individu, NiveauPhysique, RoutineQuotidienne

class IndividuForm(forms.ModelForm):
    # Allow selecting a user (staff) or default to current user (non-staff)
    user = forms.ModelChoiceField(
        queryset=User.objects.filter(individu__isnull=True),
        required=False,
        label="Utilisateur"
    )

    class Meta:
        model = Individu
        # Include 'user' to optionally select target account (especially for staff)
        fields = ['user', 'nom', 'age', 'poids', 'taille', 'sexe', 'objectif_sante', 'niveau_physique', 'routine_quotidienne']
        widgets = {
            'objectif_sante': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        # allow the view to pass a 'readonly_name' kwarg to disable editing the name field
        readonly_name = kwargs.pop('readonly_name', False)
        request_user = kwargs.pop('request_user', None)
        super().__init__(*args, **kwargs)
        if readonly_name and 'nom' in self.fields:
            self.fields['nom'].widget.attrs['readonly'] = True

        # Restrict user field based on permissions
        if 'user' in self.fields:
            if request_user and not getattr(request_user, 'is_staff', False):
                # Non-staff can only target themselves and only if they don't already have a profile
                self.fields['user'].queryset = User.objects.filter(id=request_user.id, individu__isnull=True)
            else:
                # Staff can choose any account without an Individu profile
                self.fields['user'].queryset = User.objects.filter(individu__isnull=True)