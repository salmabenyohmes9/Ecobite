from rest_framework import serializers
from .models import Individu, NiveauPhysique, RoutineQuotidienne

class NiveauPhysiqueSerializer(serializers.ModelSerializer):
    class Meta:
        model = NiveauPhysique
        fields = '__all__'

class RoutineQuotidienneSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoutineQuotidienne
        fields = '__all__'

class IndividuSerializer(serializers.ModelSerializer):
    niveau_physique = NiveauPhysiqueSerializer(read_only=True)
    routine_quotidienne = RoutineQuotidienneSerializer(read_only=True)
    
    class Meta:
        model = Individu
        fields = '__all__'