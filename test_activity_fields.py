#!/usr/bin/env python
"""
Test des champs du modèle ActiviteExercice
"""

from ActivityExercice.models import ActiviteExercice

def test_model_fields():
    """Tester les champs du modèle"""

    print("=== CHAMPS DU MODELE ACTIVITEEXERCICE ===")
    model = ActiviteExercice
    for field in model._meta.fields:
        print(f'{field.name}: {field.__class__.__name__}')

    print("\n=== PREMIERE ACTIVITE (si elle existe) ===")
    try:
        a = ActiviteExercice.objects.first()
        if a:
            print(f'ID: {a.id}')
            print(f'Available attributes: {[attr for attr in dir(a) if not attr.startswith("_")]}')

            # Test des noms de champs possibles
            possible_names = ['calories_brulees', 'calories_brulées', 'calories']
            for name in possible_names:
                if hasattr(a, name):
                    print(f'Champ {name}: {getattr(a, name)}')
                else:
                    print(f'Champ {name}: NON TROUVE')
        else:
            print('Aucune activite trouvee')
    except Exception as e:
        print(f'Erreur: {e}')

if __name__ == "__main__":
    test_model_fields()
