#!/usr/bin/env python
"""
CREATION DE DONNEES DE TEST - DURABILITE ET ROUTINES
"""

import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from AlimentationNutrition.models import DurabilitéLifestyle, RoutineQuotidienne
from userprofil.models import Individu

def create_test_data():
    """Créer des données de test pour les nouveaux modèles"""

    print("=== CREATION DONNEES DE TEST - DURABILITE ===")

    # Vérifier si les données existent déjà
    if DurabilitéLifestyle.objects.exists():
        print("Données de durabilité déjà existantes")
        return

    try:
        # Récupérer un individu pour les tests
        individu = Individu.objects.first()
        if not individu:
            print("Aucun individu trouvé - création impossible")
            return

        # Créer des aspects de durabilité
        durabilites_data = [
            {
                'nom': 'Pommes bio locales',
                'type_durabilite': 'bio',
                'empreinte_carbone': 0.3,
                'saisonnalite': 'automne',
                'description': 'Pommes cultivées biologiquement dans la région, réduisant l\'empreinte carbone du transport.'
            },
            {
                'nom': 'Transport en vélo',
                'type_durabilite': 'transport_ecolo',
                'empreinte_carbone': 0.0,
                'saisonnalite': 'toute_annee',
                'description': 'Utilisation du vélo pour les trajets courts, impact carbone nul.'
            },
            {
                'nom': 'Légumes de saison',
                'type_durabilite': 'aliments_saison',
                'empreinte_carbone': 0.8,
                'saisonnalite': 'printemps',
                'description': 'Consommation de légumes produits localement selon les saisons.'
            },
            {
                'nom': 'Énergie solaire',
                'type_durabilite': 'energie_renouvelable',
                'empreinte_carbone': 0.05,
                'saisonnalite': 'toute_annee',
                'description': 'Utilisation de panneaux solaires pour l\'électricité domestique.'
            },
            {
                'nom': 'Produits locaux',
                'type_durabilite': 'local',
                'empreinte_carbone': 1.2,
                'saisonnalite': 'toute_annee',
                'description': 'Préférence pour les produits fabriqués localement pour réduire le transport.'
            },
            {
                'nom': 'Faible empreinte viande',
                'type_durabilite': 'faible_empreinte',
                'empreinte_carbone': 2.5,
                'saisonnalite': 'toute_annee',
                'description': 'Consommation modérée de viande avec préférence pour les élevages durables.'
            }
        ]

        # Créer les durabilités
        durabilites_crees = []
        for data in durabilites_data:
            durabilite = DurabilitéLifestyle.objects.create(**data)
            durabilites_crees.append(durabilite)
            print(f"Durabilité créée: {durabilite.nom}")

        print(f"\nTotal durabilités créées: {len(durabilites_crees)}")

        # Créer des routines quotidiennes
        routines_data = [
            {
                'nom': 'Tri des déchets',
                'frequence': 'quotidienne',
                'jour_semaine': 'tous_jours',
                'duree': 5,
                'description': 'Tri quotidien des déchets recyclables et organiques.',
                'actif': True
            },
            {
                'nom': 'Vélo pour les courses',
                'frequence': 'hebdomadaire',
                'jour_semaine': 'samedi',
                'duree': 45,
                'description': 'Utilisation du vélo pour faire les courses alimentaires.',
                'actif': True
            },
            {
                'nom': 'Jardinage urbain',
                'frequence': 'hebdomadaire',
                'jour_semaine': 'dimanche',
                'duree': 60,
                'description': 'Entretien d\'un petit jardin potager sur le balcon.',
                'actif': True
            },
            {
                'nom': 'Réduction consommation électrique',
                'frequence': 'quotidienne',
                'jour_semaine': 'tous_jours',
                'duree': 10,
                'description': 'Vérification et optimisation de la consommation électrique quotidienne.',
                'actif': True
            },
            {
                'nom': 'Achat produits locaux',
                'frequence': 'mensuelle',
                'jour_semaine': 'samedi',
                'duree': 90,
                'description': 'Visite mensuelle des marchés locaux pour acheter des produits régionaux.',
                'actif': False
            }
        ]

        # Créer les routines (associer aux durabilités créées)
        routines_crees = 0
        for i, data in enumerate(routines_data):
            if i < len(durabilites_crees):
                data['durabilite'] = durabilites_crees[i]
                routine = RoutineQuotidienne.objects.create(**data)
                routines_crees += 1
                print(f"Routine créée: {routine.nom}")

        print(f"\nTotal routines créées: {routines_crees}")
        print("\n=== DONNEES DE TEST CREEES AVEC SUCCES ===")

    except Exception as e:
        print(f"Erreur lors de la création des données: {e}")

if __name__ == "__main__":
    create_test_data()
