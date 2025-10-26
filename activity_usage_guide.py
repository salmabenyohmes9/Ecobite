#!/usr/bin/env python
"""
GUIDE UTILISATION - SUPPRESSION ACTIVITES
"""

def show_usage_guide():
    """Guide d'utilisation de la nouvelle fonctionnalite"""

    print("=" * 80)
    print("SUPPRESSION ACTIVITES - GUIDE D'UTILISATION")
    print("=" * 80)

    print("\n1. ACCEDER A LA PAGE:")
    print("   http://127.0.0.1:8000/activity/")

    print("\n2. VOIR LES ACTIVITES:")
    print("   - 164 activites disponibles")
    print("   - Colonnes: ID, Individu, Type, Duree, Intensite, Calories, Date")
    print("   - Boutons: Voir, Modifier, Supprimer")

    print("\n3. SUPPRIMER UNE ACTIVITE:")
    print("   - Cliquer sur le bouton rouge (poubelle)")
    print("   - Dialogue: 'Etes-vous sur de vouloir supprimer cette activite ?'")
    print("   - Annuler = reste sur la page")
    print("   - Confirmer = suppression immediate")

    print("\n4. MESSAGES SYSTEME:")
    print("   - Message vert: 'Activite supprimee avec succes!'")
    print("   - Message rouge: 'L'activite n'existe pas' (si ID invalide)")
    print("   - Fermeture automatique des messages")

    print("\n5. TESTS A FAIRE:")
    print("   [ ] Supprimer une activite existante")
    print("   [ ] Verifier message de confirmation")
    print("   [ ] Tester URL d'activite inexistante")
    print("   [ ] Verifier messages colores")
    print("   [ ] Tester API JSON")

    print("\n6. FONCTIONNALITES ADDITIONNELLES:")
    print("   - API: http://127.0.0.1:8000/activity/api/activites/")
    print("   - Ajout: http://127.0.0.1:8000/activity/ajouter/")
    print("   - Detail: http://127.0.0.1:8000/activity/[ID]/")

    print("\n7. DONNEES DE TEST:")
    print("   - Alice Duponttt: Football, Basketball, Tennis")
    print("   - Autres individus avec activites variees")
    print("   - Intensites: faible, moderee, intense")

    print("\n" + "=" * 80)
    print("SECURITE ET UX")
    print("=" * 80)
    print("Confirmation obligatoire avant suppression")
    print("Gestion d'erreur pour activites inexistantes")
    print("Messages informatifs en francais")
    print("Design Bootstrap moderne")
    print("Redirections automatiques")
    print()
    print("Experience identique aux individus!")
    print("=" * 80)

if __name__ == "__main__":
    show_usage_guide()
