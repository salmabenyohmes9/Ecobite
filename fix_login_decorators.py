#!/usr/bin/env python
"""
Script pour corriger les décorateurs manquants dans ontologie/views.py
"""

import re

def fix_login_decorators():
    """Ajoute les décorateurs @login_required aux fonctions API"""

    views_file = 'c:\\Users\\maram\\django\\ecobite\\ontologie\\views.py'

    # Lire le fichier
    with open(views_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Ajouter les décorateurs aux fonctions API
    replacements = [
        (r'def api_classes\(request\):',
         '@login_required\ndef api_classes(request):'),

        (r'def api_properties\(request\):',
         '@login_required\ndef api_properties(request):'),

        (r'def api_individuals\(request\):',
         '@login_required\ndef api_individuals(request):'),

        (r'def mapping_view\(request\):',
         '@login_required\ndef mapping_view(request):'),

        (r'def semantic_validation\(request\):',
         '@login_required\ndef semantic_validation(request):'),
    ]

    # Appliquer les remplacements
    for pattern, replacement in replacements:
        content = re.sub(pattern, replacement, content)

    # Écrire le fichier corrigé
    with open(views_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print("SUCCES: Decorateurs @login_required ajoutes aux fonctions API")
    print("Redemarrage du serveur Django necessaire")

    return True

if __name__ == "__main__":
    print("Correction des decorateurs dans ontologie/views.py...")
    success = fix_login_decorators()

    if success:
        print("\nSUCCES: Corrections appliquees!")
        print("Redemarrez le serveur Django: python manage.py runserver")
    else:
        print("\nERREUR: Echec des corrections.")
