#!/usr/bin/env python3
"""
Script pour corriger les individus orphelins (sans utilisateur associé)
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

def fix_orphan_individus():
    """Corriger les individus orphelins"""
    print("=== CORRECTION INDIVIDUS ORPHELINS ===")
    
    # Trouver tous les individus
    all_individus = Individu.objects.all()
    print(f"Total individus dans la base: {all_individus.count()}")
    
    orphans = []
    valid_individus = []
    
    for individu in all_individus:
        try:
            # Tenter d'accéder à l'utilisateur
            user = individu.user
            valid_individus.append(individu)
            print(f"✅ Individu {individu.id}: {individu.nom} -> User: {user.username}")
        except User.DoesNotExist:
            orphans.append(individu)
            print(f"❌ Individu {individu.id}: {individu.nom} -> ORPHELIN (pas d'utilisateur)")
    
    print(f"\nRESUME:")
    print(f"  Individus valides: {len(valid_individus)}")
    print(f"  Individus orphelins: {len(orphans)}")
    
    if orphans:
        print(f"\nINDIVIDUS ORPHELINS DETECTES:")
        for individu in orphans:
            print(f"  ID {individu.id}: {individu.nom} (âge: {individu.age}, sexe: {individu.sexe})")
        
        print(f"\nOPTIONS DE CORRECTION:")
        print(f"1. Supprimer les individus orphelins")
        print(f"2. Créer des utilisateurs pour les individus orphelins")
        print(f"3. Ne rien faire (laisser l'erreur de gestion dans le code)")
        
        choice = input("\nChoisissez une option (1/2/3): ").strip()
        
        if choice == "1":
            print(f"\nSuppression des individus orphelins...")
            for individu in orphans:
                print(f"  Suppression de {individu.nom} (ID: {individu.id})")
                individu.delete()
            print(f"✅ {len(orphans)} individus orphelins supprimés")
            
        elif choice == "2":
            print(f"\nCréation d'utilisateurs pour les individus orphelins...")
            for individu in orphans:
                # Créer un nom d'utilisateur unique
                base_username = individu.nom.lower().replace(' ', '_')
                username = base_username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}_{counter}"
                    counter += 1
                
                # Créer l'utilisateur
                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@example.com",
                    password="temppass123",
                    first_name=individu.nom.split()[0] if individu.nom.split() else individu.nom,
                    last_name=" ".join(individu.nom.split()[1:]) if len(individu.nom.split()) > 1 else ""
                )
                
                # Associer l'utilisateur à l'individu
                individu.user = user
                individu.save()
                
                print(f"  ✅ Créé utilisateur '{username}' pour {individu.nom} (ID: {individu.id})")
            
            print(f"✅ {len(orphans)} utilisateurs créés et associés")
            
        else:
            print("Aucune action effectuée. L'erreur de gestion dans le code devrait gérer le problème.")
    
    else:
        print("\n✅ Aucun individu orphelin détecté. Tous les individus ont un utilisateur associé.")
    
    return len(orphans)

if __name__ == '__main__':
    print("=" * 60)
    print("CORRECTION INDIVIDUS ORPHELINS")
    print("=" * 60)
    
    try:
        orphan_count = fix_orphan_individus()
        
        print("\n" + "=" * 60)
        print("CORRECTION TERMINEE")
        print("=" * 60)
        
        if orphan_count == 0:
            print("✅ Aucun problème détecté")
        else:
            print(f"✅ {orphan_count} individus orphelins traités")
        
        print("✅ L'erreur RelatedObjectDoesNotExist devrait être résolue")
        print("=" * 60)
        
    except Exception as e:
        print(f"ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
