#!/usr/bin/env python
"""
GUIDE FINAL - CRUD ALIMENTATION
"""

def show_usage_guide():
    """Guide d'utilisation du CRUD Alimentation"""

    print("=" * 80)
    print("CRUD ALIMENTATION - GUIDE D'UTILISATION")
    print("=" * 80)

    print("\n1. ACCEDER AU SYSTEME:")
    print("   python manage.py runserver")
    print("   http://127.0.0.1:8000/alimentation/aliments/")

    print("\n2. GESTION DES ALIMENTS:")
    print("   - 21 aliments disponibles")
    print("   - CRUD complet: Create, Read, Update, Delete")
    print("   - Score nutritionnel automatique")
    print("   - Protection contre suppression si utilise")

    print("\n3. GESTION DES REGIMES:")
    print("   - Regimes avec types (vegan, vegetarien, etc.)")
    print("   - Aliments recommandes (ManyToMany)")
    print("   - Statistiques de participants")
    print("   - Protection contre suppression si suivi")

    print("\n4. BOUTONS DE SUPPRESSION:")
    print("   ALIMENTS: Bouton rouge (poubelle)")
    print("   REGIMES: Bouton rouge (poubelle)")
    print("   CONFIRMATION: Dialogue JavaScript obligatoire")
    print("   PROTECTION: Desactive si relations existantes")

    print("\n5. FONCTIONNALITES:")
    print("   - Messages d'erreur conviviaux")
    print("   - Statistiques en temps reel")
    print("   - Navigation entre modules")
    print("   - API JSON disponible")

    print("\n6. TESTS A FAIRE:")
    print("   [ ] Supprimer un aliment non utilise")
    print("   [ ] Tester suppression aliment utilise")
    print("   [ ] Supprimer un regime sans participants")
    print("   [ ] Tester suppression regime avec participants")
    print("   [ ] Verifier scores nutritionnels")
    print("   [ ] Tester API JSON")

    print("\n7. NAVIGATION:")
    print("   ALIMENTS -> REGIMES (bouton 'Voir les Regimes')")
    print("   REGIMES -> ALIMENTS (bouton 'Voir les Aliments')")
    print("   Navigation bidirectionnelle fluide")

    print("\n8. DONNEES DE TEST:")
    print("   Aliments: Pomme, Banane, Saumon, Riz, etc.")
    print("   Regimes: Equilibre, Vegan, Vegetarien, Hyperproteine")
    print("   Nutriments: Proteines, Vitamines, Mineraux")

    print("\n" + "=" * 80)
    print("EXPERIENCE UTILISATEUR")
    print("=" * 80)
    print("Interface moderne et intuitive")
    print("Design Bootstrap responsive")
    print("Confirmation avant suppression")
    print("Messages informatifs en francais")
    print("Gestion d'erreur elegante")
    print()
    print("Systeme de nutrition complet!")
    print("=" * 80)

if __name__ == "__main__":
    show_usage_guide()
