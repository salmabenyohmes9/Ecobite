from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from userprofil.models import Individu, NiveauPhysique, RoutineQuotidienne
from ActivityExercice.models import TypeExercice, ActiviteExercice
from AlimentationNutrition.models import Aliment, NutrimentEssentiel, RegimeAlimentaire, EquilibreNutritif
from durabiliteImparctEnvironnement.models import EmpreinteCarbone, DurabiliteLifestyle
from RecommandationScore.models import PlanExercice, PlanNutritionnel, PlanDurable, ScoreBienEtre
import random
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Peupler la base de données avec des données de test'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Supprimer les données existantes')

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Suppression des données existantes...')
            # Supprimer dans l'ordre inverse des dépendances
            ScoreBienEtre.objects.all().delete()
            PlanDurable.objects.all().delete()
            PlanNutritionnel.objects.all().delete()
            PlanExercice.objects.all().delete()
            DurabiliteLifestyle.objects.all().delete()
            EmpreinteCarbone.objects.all().delete()
            RegimeAlimentaire.objects.all().delete()
            Aliment.objects.all().delete()
            NutrimentEssentiel.objects.all().delete()
            ActiviteExercice.objects.all().delete()
            TypeExercice.objects.all().delete()
            Individu.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        self.stdout.write('Creation des donnees de test...')

        # Creer des nutriments essentiels
        nutriments_data = [
            ('Proteines', 'proteine'),
            ('Glucides complexes', 'glucide'),
            ('Lipides sains', 'lipide'),
            ('Vitamine C', 'vitamine'),
            ('Vitamine D', 'vitamine'),
            ('Calcium', 'mineral'),
            ('Fer', 'mineral'),
            ('Magnesium', 'mineral'),
        ]

        nutriments = []
        for nom, type_nutriment in nutriments_data:
            nutriment, created = NutrimentEssentiel.objects.get_or_create(
                nom=nom,
                defaults={'type_nutriment': type_nutriment, 'description': f'Information sur {nom}'}
            )
            nutriments.append(nutriment)

        # Creer des niveaux physiques
        # Créer des niveaux physiques
        niveaux = []
        for niveau_nom in ['debutant', 'intermediaire', 'avance']:
            niveau, created = NiveauPhysique.objects.get_or_create(
                niveau=niveau_nom,
                defaults={}
            )
            niveaux.append(niveau)

        # Créer des routines quotidiennes
        routines = []
        routines_data = [
            ('quotidienne', 1),
            ('hebdomadaire', 3),
            ('occasionnelle', 1),
        ]
        for freq, freq_hab in routines_data:
            routine, created = RoutineQuotidienne.objects.get_or_create(
                frequence=freq,
                defaults={'frequence_habitude': freq_hab}
            )
            routines.append(routine)

        # Créer des types d'exercices
        types_exercice = []
        types_data = [
            ('Course à pied', 'cardio', 'Exercice cardiovasculaire excellent pour la santé'),
            ('Musculation', 'musculation', 'Développement de la force musculaire'),
            ('Yoga', 'yoga', 'Amélioration de la souplesse et relaxation'),
            ('Football', 'sport_co', 'Sport collectif dynamique'),
            ('Natation', 'cardio', 'Exercice complet sans impact'),
        ]
        for nom, type_ex, desc in types_data:
            type_ex, created = TypeExercice.objects.get_or_create(
                nom=nom,
                defaults={'type_exercice': type_ex, 'description': desc}
            )
            types_exercice.append(type_ex)

        # Créer des aliments
        aliments_data = [
            ('Pomme', 'fruit', 52, 0.3, 14, 0.2),
            ('Banane', 'fruit', 89, 1.1, 23, 0.3),
            ('Carotte', 'legume', 41, 0.9, 10, 0.2),
            ('Épinards', 'legume', 23, 2.9, 3.6, 0.4),
            ('Poulet', 'viande_poisson', 165, 31, 0, 3.6),
            ('Saumon', 'viande_poisson', 208, 20, 0, 13),
            ('Riz complet', 'cereale', 111, 2.6, 23, 0.9),
            ('Pain complet', 'cereale', 247, 13, 41, 4.2),
            ('Yaourt nature', 'produit_laitier', 59, 10, 3.6, 0.4),
            ('Fromage', 'produit_laitier', 402, 25, 1.3, 33),
        ]

        aliments = []
        for nom, cat, cal, prot, gluc, lip in aliments_data:
            aliment, created = Aliment.objects.get_or_create(
                nom=nom,
                defaults={
                    'categorie': cat,
                    'calories_aliment': cal,
                    'proteines': prot,
                    'glucides': gluc,
                    'lipides': lip,
                }
            )
            # Ajouter des nutriments aléatoires
            aliment.nutriments.add(*random.sample(nutriments, random.randint(1, 3)))
            aliments.append(aliment)

        # Créer des empreintes carbone
        empreintes_data = [
            (0.3, 'Empreinte très faible pour les fruits locaux'),
            (0.5, 'Empreinte modérée'),
            (1.2, 'Empreinte moyenne'),
            (2.8, 'Empreinte élevée pour la viande'),
            (8.5, 'Empreinte très élevée pour certains poissons'),
            (0.8, 'Empreinte pour les céréales'),
            (0.4, 'Empreinte faible pour les légumes'),
            (1.5, 'Empreinte pour les produits laitiers'),
        ]

        for i, (aliment, (empreinte, desc)) in enumerate(zip(aliments, empreintes_data)):
            EmpreinteCarbone.objects.get_or_create(
                aliment=aliment,
                defaults={'valeur': empreinte, 'description': desc}
            )

        # Créer des plans d'exercices
        plans_exercice = []
        plans_data = [
            ('Débutant complet', 'Programme pour débutants', 8, 'debutant'),
            ('Intermédiaire tonique', 'Programme de tonification', 6, 'intermediaire'),
            ('Avancé performance', 'Programme haute performance', 10, 'avance'),
        ]
        for nom, desc, duree, niveau in plans_data:
            plan, created = PlanExercice.objects.get_or_create(
                nom=nom,
                defaults={
                    'description': desc,
                    'duree_semaine': duree,
                    'niveau_physique_recommandé': niveau,
                }
            )
            plans_exercice.append(plan)

        # Créer des plans nutritionnels
        plans_nutrition = []
        plans_nut_data = [
            ('Perte de poids', 'Régime pour perdre du poids', 1800),
            ('Maintien', 'Régime d\'équilibre', 2200),
            ('Prise de masse', 'Régime hyperprotéiné', 2800),
        ]
        for nom, desc, calories in plans_nut_data:
            plan, created = PlanNutritionnel.objects.get_or_create(
                nom=nom,
                defaults={
                    'description': desc,
                    'objectif': nom.lower(),
                    'apport_calorique_journalier': calories,
                }
            )
            plans_nutrition.append(plan)

        # Créer des plans durables
        plans_durables = []
        plans_dur_data = [
            ('Écologique local', 'Consommation locale et de saison', 45),
            ('Zéro déchet', 'Réduction maximale des déchets', 60),
            ('Végétarien durable', 'Régime végétarien éco-responsable', 35),
        ]
        for nom, desc, reduction in plans_dur_data:
            plan, created = PlanDurable.objects.get_or_create(
                nom=nom,
                defaults={
                    'description': desc,
                    'reduction_empreinte': reduction,
                }
            )
            plans_durables.append(plan)

        # Créer des régimes alimentaires
        regimes_data = [
            ('Régime méditerranéen', 'equilibre', 'Régime sain et équilibré'),
            ('Régime végétarien', 'vegetarien', 'Sans viande mais avec œufs et lait'),
            ('Régime vegan', 'vegan', '100% végétal'),
            ('Régime hyperprotéiné', 'hyperproteine', 'Riche en protéines'),
        ]
        for nom, type_regime, desc in regimes_data:
            regime, created = RegimeAlimentaire.objects.get_or_create(
                nom=nom,
                defaults={
                    'type_regime': type_regime,
                    'description': desc,
                }
            )
            # Ajouter des aliments selon le type de régime
            if type_regime == 'vegan':
                regime.aliments_recommandes.add(*[a for a in aliments if a.categorie in ['fruit', 'legume', 'cereale']])
            elif type_regime == 'vegetarien':
                regime.aliments_recommandes.add(*[a for a in aliments if a.categorie != 'viande_poisson'])
            else:
                regime.aliments_recommandes.add(*aliments)

        # Créer des utilisateurs et individus de test
        users_data = [
            ('Alice Dupont', 28, 65, 168, 'femme', 'Amélioration fitness'),
            ('Bob Martin', 35, 80, 180, 'homme', 'Perte de poids'),
            ('Claire Bernard', 42, 55, 165, 'femme', 'Maintien santé'),
            ('David Petit', 31, 75, 175, 'homme', 'Prise de masse'),
        ]

        individus = []
        for nom, age, poids, taille, sexe, objectif in users_data:
            # Créer utilisateur
            username = nom.lower().replace(' ', '.')
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': nom.split()[0],
                    'last_name': ' '.join(nom.split()[1:]),
                    'email': f'{username}@example.com',
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            # Créer individu
            individu, created = Individu.objects.get_or_create(
                user=user,
                defaults={
                    'nom': nom,
                    'age': age,
                    'poids': poids,
                    'taille': taille,
                    'sexe': sexe,
                    'objectif_sante': objectif,
                    'niveau_physique': random.choice(niveaux),
                    'routine_quotidienne': random.choice(routines),
                }
            )
            individus.append(individu)

        # Créer des activités physiques de test
        for individu in individus:
            for _ in range(random.randint(5, 15)):
                ActiviteExercice.objects.create(
                    individu=individu,
                    type_exercice=random.choice(types_exercice),
                    duree_exercice=random.randint(20, 90),
                    intensite_exercice=random.choice(['faible', 'moderee', 'intense']),
                    calories_brulées=random.randint(100, 600),
                    date=datetime.now() - timedelta(days=random.randint(0, 30))
                )

        # Créer des alimentations et équilibres nutritifs
        for individu in individus:
            # Créer un régime par défaut
            regime_equilibre, created = RegimeAlimentaire.objects.get_or_create(
                nom=f"Régime équilibré pour {individu.nom}",
                defaults={
                    'type_regime': 'equilibre',
                    'description': 'Régime équilibré personnalisé'
                }
            )
            regime_equilibre.aliments_recommandes.add(*aliments)

            # Créer l'alimentation
            alimentation, created = individu.alimentation_set.get_or_create(
                regime=regime_equilibre,
                defaults={'date_debut': datetime.now().date()}
            )

            # Créer l'équilibre nutritif
            equilibre, created = EquilibreNutritif.objects.get_or_create(
                alimentation=alimentation,
                defaults={
                    'apport_energetique': 2200,
                    'apport_quotidien_recommandé': 'Équilibre nutritionnel standard',
                    'apport_micro_nutriments': 'Tous les nutriments essentiels couverts'
                }
            )

        # Créer des scores de bien-être
        for individu in individus:
            ScoreBienEtre.objects.get_or_create(
                individu=individu,
                defaults={
                    'score_physique': random.uniform(60, 95),
                    'score_nutritionnel': random.uniform(55, 90),
                }
            )

        self.stdout.write(
            self.style.SUCCESS(f'Donnees de test creees avec succes!\n'
                             f'   - {len(nutriments)} nutriments essentiels\n'
                             f'   - {len(aliments)} aliments\n'
                             f'   - {len(individus)} utilisateurs de test\n'
                             f'   - {len(types_exercice)} types d\'exercices\n'
                             f'   - {len(plans_exercice)} plans d\'exercices\n'
                             f'   - {len(plans_nutrition)} plans nutritionnels\n'
                             f'   - {len(plans_durables)} plans durables')
        )
