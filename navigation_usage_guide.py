#!/usr/bin/env python
"""
GUIDE UTILISATION - NAVIGATION ACTIVITY/TYPES
"""

def show_usage_guide():
    """Guide d'utilisation de la navigation"""

    print("=" * 80)
    print("NAVIGATION ACTIVITY/TYPES - GUIDE D'UTILISATION")
    print("=" * 80)

    print("\n1. DEMARRER LE SERVEUR:")
    print("   python manage.py runserver")

    print("\n2. PAGE PRINCIPALE ACTIVITES:")
    print("   http://127.0.0.1:8000/activity/")
    print("   -> Liste des 164 activites")
    print("   -> Bouton 'Gerer les Types' en haut a droite")

    print("\n3. ACCEDER AUX TYPES D'EXERCICES:")
    print("   - Cliquer 'Gerer les Types'")
    print("   -> http://127.0.0.1:8000/activity/types/")
    print("   -> Liste des 7 types d'exercices")

    print("\n4. REVENIR AUX ACTIVITES:")
    print("   - Bouton 'Retour aux Activites' (fleche gauche)")
    print("   -> Retour automatique a la page principale")

    print("\n5. NAVIGATION COMPLETE:")
    print("   ACTIVITES -> TYPES (bouton bleu)")
    print("   TYPES -> ACTIVITES (fleche retour)")
    print("   Navigation bidirectionnelle fluide")

    print("\n6. AUTRES ACTIONS:")
    print("   - Ajouter types: bouton vert '+'")
    print("   - Modifier types: bouton edit")
    print("   - Supprimer types: bouton poubelle (si pas utilise)")

    print("\n7. FONCTIONNALITES:")
    print("   - 164 activites disponibles")
    print("   - 7 types d'exercices")
    print("   - CRUD complet pour les deux")
    print("   - Confirmation avant suppression")
    print("   - Messages d'information")

    print("\n8. AUTHENTIFICATION:")
    print("   - Se connecter si page de login")
    print("   - Utiliser les identifiants existants")

    print("\n" + "=" * 80)
    print("EXPERIENCE UTILISATEUR")
    print("=" * 80)
    print("Navigation intuitive et coherente")
    print("Boutons bien places et explicites")
    print("Design Bootstrap moderne")
    print("Transitions fluides")
    print()
    print("Systeme de gestion complet!")
    print("=" * 80)

if __name__ == "__main__":
    show_usage_guide()
