#!/usr/bin/env python3
"""
Vérifier l'individu ID 13 spécifiquement
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from django.contrib.auth.models import User
from userprofil.models import Individu

def check_individu_13():
    """Vérifier l'individu ID 13"""
    print("=== VERIFICATION INDIVIDU ID 13 ===")
    
    try:
        individu = Individu.objects.get(id=13)
        print(f"Individu trouve: ID {individu.id}, Nom: {individu.nom}")
        
        try:
            user = individu.user
            print(f"Utilisateur associe: {user.username}")
            print("OK - Pas de probleme avec cet individu")
        except User.DoesNotExist:
            print("PROBLEME: Cet individu n'a pas d'utilisateur associe")
            print("SOLUTION 1: Supprimer cet individu")
            print("SOLUTION 2: Lui creer un utilisateur")
            
            # Proposer de supprimer
            response = input("Voulez-vous supprimer cet individu orphelin? (y/n): ")
            if response.lower() == 'y':
                individu.delete()
                print("Individu supprime avec succes")
                return True
            else:
                print("Individu conserve - l'erreur de gestion dans le code gerera le probleme")
                return False
                
    except Individu.DoesNotExist:
        print("Aucun individu avec l'ID 13 trouve")
        print("Le probleme pourrait etre resolu ou l'ID a change")
        return True
    
    return True

if __name__ == '__main__':
    print("=" * 50)
    print("VERIFICATION INDIVIDU ID 13")
    print("=" * 50)
    
    try:
        success = check_individu_13()
        
        print("\n" + "=" * 50)
        print("VERIFICATION TERMINEE")
        print("=" * 50)
        
        if success:
            print("Le probleme devrait etre resolu")
            print("Testez maintenant: http://127.0.0.1:8000/userprofil/13/modifier/")
        else:
            print("Le code de gestion d'erreur devrait gerer le probleme")
        
        print("=" * 50)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
