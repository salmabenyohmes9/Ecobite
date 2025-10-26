from django.core.management.base import BaseCommand
from ontologie.models import RDFClass, RDFProperty, RDFIndividual, RDFTriple, OntologieMapping

class Command(BaseCommand):
    help = 'Initialise l\'ontologie RDF avec les concepts de la vie durable'

    def handle(self, *args, **options):
        self.stdout.write('Initialisation de l\'ontologie RDF...')

        # Créer les classes RDF
        classes_data = [
            # Classes principales
            ('http://example.org/ontologie_vie_durable#Individu', 'Individu', 'Classe représentant un individu avec ses caractéristiques personnelles et ses habitudes de vie', None),
            ('http://example.org/ontologie_vie_durable#Aliment', 'Aliment', 'Classe représentant les différents types d\'aliments', None),
            ('http://example.org/ontologie_vie_durable#NutrimentEssentiel', 'Nutriment Essentiel', 'Classe représentant les nutriments essentiels pour la santé', None),
            ('http://example.org/ontologie_vie_durable#TypeExercice', 'Type Exercice', 'Classe représentant les types d\'exercices physiques', None),
            ('http://example.org/ontologie_vie_durable#Alimentation', 'Alimentation', 'Classe représentant les différents types de régimes alimentaires', None),
            ('http://example.org/ontologie_vie_durable#DurabilitéLifestyle', 'Durabilité Lifestyle', 'Classe représentant l\'impact environnemental des habitudes de vie', None),
            ('http://example.org/ontologie_vie_durable#Saisonnalité', 'Saisonnalité', 'Classe représentant la saisonnalité des aliments', None),
            ('http://example.org/ontologie_vie_durable#ScoreBienÊtre', 'Score Bien-Être', 'Classe représentant les scores de bien-être d\'un individu', None),
            ('http://example.org/ontologie_vie_durable#RecommandationHybride', 'Recommandation Hybride', 'Classe représentant les recommandations personnalisées', None),

            # Sous-classes d'Aliment
            ('http://example.org/ontologie_vie_durable#Fruit', 'Fruit', 'Aliment de type fruit', 'http://example.org/ontologie_vie_durable#Aliment'),
            ('http://example.org/ontologie_vie_durable#Légume', 'Légume', 'Aliment de type légume', 'http://example.org/ontologie_vie_durable#Aliment'),
            ('http://example.org/ontologie_vie_durable#Céréale', 'Céréale', 'Aliment de type céréale', 'http://example.org/ontologie_vie_durable#Aliment'),
            ('http://example.org/ontologie_vie_durable#ViandePoisson', 'Viande et Poisson', 'Aliment de type viande ou poisson', 'http://example.org/ontologie_vie_durable#Aliment'),
            ('http://example.org/ontologie_vie_durable#ProduitLaitier', 'Produit Laitier', 'Aliment de type produit laitier', 'http://example.org/ontologie_vie_durable#Aliment'),

            # Sous-classes de TypeExercice
            ('http://example.org/ontologie_vie_durable#Intérieur', 'Intérieur', 'Exercice pratiqué en intérieur', 'http://example.org/ontologie_vie_durable#TypeExercice'),
            ('http://example.org/ontologie_vie_durable#Extérieur', 'Extérieur', 'Exercice pratiqué en extérieur', 'http://example.org/ontologie_vie_durable#TypeExercice'),

            # Sous-classes d'Alimentation
            ('http://example.org/ontologie_vie_durable#RégimeÉquilibré', 'Régime Équilibré', 'Régime alimentaire équilibré', 'http://example.org/ontologie_vie_durable#Alimentation'),
            ('http://example.org/ontologie_vie_durable#RégimeVégétarien', 'Régime Végétarien', 'Régime alimentaire végétarien', 'http://example.org/ontologie_vie_durable#Alimentation'),
            ('http://example.org/ontologie_vie_durable#RégimeVegan', 'Régime Vegan', 'Régime alimentaire vegan', 'http://example.org/ontologie_vie_durable#Alimentation'),
            ('http://example.org/ontologie_vie_durable#RégimeHyperprotéiné', 'Régime Hyperprotéiné', 'Régime alimentaire riche en protéines', 'http://example.org/ontologie_vie_durable#Alimentation'),

            # Sous-classes de DurabilitéLifestyle
            ('http://example.org/ontologie_vie_durable#FaibleEmpreinteCarbone', 'Faible Empreinte Carbone', 'Habitudes de vie à empreinte carbone', 'http://example.org/ontologie_vie_durable#DurabilitéLifestyle'),
            ('http://example.org/ontologie_vie_durable#AlimentsDeSaison', 'Aliments de Saison', 'Consommation d\'aliments de saison', 'http://example.org/ontologie_vie_durable#DurabilitéLifestyle'),

            # Sous-classes d'Individu
            ('http://example.org/ontologie_vie_durable#Homme', 'Homme', 'Sous-classe d\'Individu représentant un homme', 'http://example.org/ontologie_vie_durable#Individu'),
            ('http://example.org/ontologie_vie_durable#Femme', 'Femme', 'Sous-classe d\'Individu représentant une femme', 'http://example.org/ontologie_vie_durable#Individu'),

            # Sous-classes de NutrimentEssentiel
            ('http://example.org/ontologie_vie_durable#Protéine', 'Protéine', 'Nutriment essentiel de type protéine', 'http://example.org/ontologie_vie_durable#NutrimentEssentiel'),
            ('http://example.org/ontologie_vie_durable#Glucide', 'Glucide', 'Nutriment essentiel de type glucide', 'http://example.org/ontologie_vie_durable#NutrimentEssentiel'),
            ('http://example.org/ontologie_vie_durable#Lipide', 'Lipide', 'Nutriment essentiel de type lipide', 'http://example.org/ontologie_vie_durable#NutrimentEssentiel'),
            ('http://example.org/ontologie_vie_durable#Vitamine', 'Vitamine', 'Nutriment essentiel de type vitamine', 'http://example.org/ontologie_vie_durable#NutrimentEssentiel'),
            ('http://example.org/ontologie_vie_durable#Minéral', 'Minéral', 'Nutriment essentiel de type minéral', 'http://example.org/ontologie_vie_durable#NutrimentEssentiel'),

            # Sous-classes de ScoreBienÊtre
            ('http://example.org/ontologie_vie_durable#ScorePhysique', 'Score Physique', 'Score de bien-être physique', 'http://example.org/ontologie_vie_durable#ScoreBienÊtre'),
            ('http://example.org/ontologie_vie_durable#ScoreNutritionnel', 'Score Nutritionnel', 'Score de bien-être nutritionnel', 'http://example.org/ontologie_vie_durable#ScoreBienÊtre'),

            # Sous-classes de RecommandationHybride
            ('http://example.org/ontologie_vie_durable#PlanExercice', 'Plan d\'Exercice', 'Plan de recommandations d\'exercice', 'http://example.org/ontologie_vie_durable#RecommandationHybride'),
            ('http://example.org/ontologie_vie_durable#PlanNutritionnel', 'Plan Nutritionnel', 'Plan de recommandations nutritionnelles', 'http://example.org/ontologie_vie_durable#RecommandationHybride'),
            ('http://example.org/ontologie_vie_durable#PlanDurable', 'Plan Durable', 'Plan de recommandations durables', 'http://example.org/ontologie_vie_durable#RecommandationHybride'),
        ]

        created_classes = {}
        for class_data in classes_data:
            uri, label, comment = class_data[:3]
            parent_uri = class_data[3] if len(class_data) > 3 else None
            parent_class = created_classes.get(parent_uri) if parent_uri else None
            rdf_class, created = RDFClass.objects.get_or_create(
                uri=uri,
                defaults={
                    'label': label,
                    'comment': comment,
                    'parent_class': parent_class,
                    'rdf_type': 'Class'
                }
            )
            created_classes[uri] = rdf_class
            if created:
                self.stdout.write(f'  Classe créée: {label}')

        # Créer les propriétés RDF
        properties_data = [
            # Object Properties
            ('http://example.org/ontologie_vie_durable#effectue', 'effectue', 'Relation indiquant qu\'un individu effectue une activité d\'exercice', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], ['http://example.org/ontologie_vie_durable#TypeExercice']),
            ('http://example.org/ontologie_vie_durable#suit', 'suit', 'Relation indiquant qu\'un individu suit un type d\'alimentation', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], ['http://example.org/ontologie_vie_durable#Alimentation']),
            ('http://example.org/ontologie_vie_durable#reçoit', 'reçoit', 'Relation indiquant qu\'un individu reçoit des recommandations', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], ['http://example.org/ontologie_vie_durable#RecommandationHybride']),
            ('http://example.org/ontologie_vie_durable#contient', 'contient', 'Relation indiquant qu\'un aliment contient des nutriments', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], ['http://example.org/ontologie_vie_durable#NutrimentEssentiel']),
            ('http://example.org/ontologie_vie_durable#appartient_à', 'appartient à', 'Relation indiquant qu\'un aliment appartient à un type d\'alimentation', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], ['http://example.org/ontologie_vie_durable#Alimentation']),
            ('http://example.org/ontologie_vie_durable#combine', 'combine', 'Relation indiquant qu\'une recommandation combine différents aspects', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#RecommandationHybride'], ['http://example.org/ontologie_vie_durable#DurabilitéLifestyle', 'http://example.org/ontologie_vie_durable#ÉquilibreNutritif']),
            ('http://example.org/ontologie_vie_durable#prend_en_compte', 'prend en compte', 'Relation indiquant que la durabilité prend en compte la saisonnalité', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#DurabilitéLifestyle'], ['http://example.org/ontologie_vie_durable#Saisonnalité']),

            # Datatype Properties
            ('http://example.org/ontologie_vie_durable#âge', 'âge', 'Âge de l\'individu en années', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], []),
            ('http://example.org/ontologie_vie_durable#poids', 'poids', 'Poids de l\'individu en kilogrammes', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], []),
            ('http://example.org/ontologie_vie_durable#taille', 'taille', 'Taille de l\'individu en centimètres', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], []),
            ('http://example.org/ontologie_vie_durable#sexe', 'sexe', 'Sexe de l\'individu', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], []),
            ('http://example.org/ontologie_vie_durable#objectifSanté', 'objectif santé', 'Objectif de santé de l\'individu', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Individu'], []),
            ('http://example.org/ontologie_vie_durable#caloriesAliment', 'calories aliment', 'Nombre de calories par 100g d\'aliment', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], []),
            ('http://example.org/ontologie_vie_durable#protéines', 'protéines', 'Teneur en protéines par 100g d\'aliment', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], []),
            ('http://example.org/ontologie_vie_durable#glucides', 'glucides', 'Teneur en glucides par 100g d\'aliment', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], []),
            ('http://example.org/ontologie_vie_durable#lipides', 'lipides', 'Teneur en lipides par 100g d\'aliment', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#Aliment'], []),
            ('http://example.org/ontologie_vie_durable#caloriesBrûlées', 'calories brûlées', 'Nombre de calories brûlées pendant l\'exercice', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#TypeExercice'], []),
            ('http://example.org/ontologie_vie_durable#duréeExercice', 'durée exercice', 'Durée de l\'exercice en minutes', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#TypeExercice'], []),
            ('http://example.org/ontologie_vie_durable#intensitéExercice', 'intensité exercice', 'Intensité de l\'exercice (faible, modérée, élevée)', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#TypeExercice'], []),
            ('http://example.org/ontologie_vie_durable#empreinteCarbone', 'empreinte carbone', 'Empreinte carbone en kg CO2 équivalent', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#DurabilitéLifestyle'], []),
            ('http://example.org/ontologie_vie_durable#saisonnalité', 'saisonnalité', 'Saison de disponibilité de l\'aliment', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#DurabilitéLifestyle'], []),
            ('http://example.org/ontologie_vie_durable#scorePhysique', 'score physique', 'Score de bien-être physique sur 10', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#ScoreBienÊtre'], []),
            ('http://example.org/ontologie_vie_durable#scoreNutritionnel', 'score nutritionnel', 'Score de bien-être nutritionnel sur 10', 'DatatypeProperty',
             ['http://example.org/ontologie_vie_durable#ScoreBienÊtre'], []),
            ('http://example.org/ontologie_vie_durable#individu', 'individu', 'Individu associé à un score de bien-être', 'ObjectProperty',
             ['http://example.org/ontologie_vie_durable#ScoreBienÊtre'], ['http://example.org/ontologie_vie_durable#Individu']),
        ]

        for uri, label, comment, prop_type, domains, ranges in properties_data:
            prop, created = RDFProperty.objects.get_or_create(
                uri=uri,
                defaults={
                    'label': label,
                    'comment': comment,
                    'property_type': prop_type,
                    'rdf_type': 'Property'
                }
            )
            if created:
                # Ajouter les domaines et rangs
                for domain_uri in domains:
                    if domain_uri in created_classes:
                        prop.domain.add(created_classes[domain_uri])
                for range_uri in ranges:
                    if range_uri in created_classes:
                        prop.range.add(created_classes[range_uri])

                self.stdout.write(f'  Propriété créée: {label}')

        # Créer les mappings Django
        mappings_data = [
            ('Individu', 'nom', 'http://example.org/ontologie_vie_durable#Individu', None),
            ('Individu', 'age', 'http://example.org/ontologie_vie_durable#Individu', 'http://example.org/ontologie_vie_durable#âge'),
            ('Individu', 'poids', 'http://example.org/ontologie_vie_durable#Individu', 'http://example.org/ontologie_vie_durable#poids'),
            ('Individu', 'taille', 'http://example.org/ontologie_vie_durable#Individu', 'http://example.org/ontologie_vie_durable#taille'),
            ('Individu', 'sexe', 'http://example.org/ontologie_vie_durable#Individu', 'http://example.org/ontologie_vie_durable#sexe'),
            ('Individu', 'objectif_sante', 'http://example.org/ontologie_vie_durable#Individu', 'http://example.org/ontologie_vie_durable#objectifSanté'),

            ('Aliment', 'nom', 'http://example.org/ontologie_vie_durable#Aliment', None),
            ('Aliment', 'calories_aliment', 'http://example.org/ontologie_vie_durable#Aliment', 'http://example.org/ontologie_vie_durable#caloriesAliment'),
            ('Aliment', 'proteines', 'http://example.org/ontologie_vie_durable#Aliment', 'http://example.org/ontologie_vie_durable#protéines'),
            ('Aliment', 'glucides', 'http://example.org/ontologie_vie_durable#Aliment', 'http://example.org/ontologie_vie_durable#glucides'),
            ('Aliment', 'lipides', 'http://example.org/ontologie_vie_durable#Aliment', 'http://example.org/ontologie_vie_durable#lipides'),

            ('ActiviteExercice', '', 'http://example.org/ontologie_vie_durable#TypeExercice', None),
            ('ActiviteExercice', 'duree_exercice', 'http://example.org/ontologie_vie_durable#TypeExercice', 'http://example.org/ontologie_vie_durable#duréeExercice'),
            ('ActiviteExercice', 'calories_brulées', 'http://example.org/ontologie_vie_durable#TypeExercice', 'http://example.org/ontologie_vie_durable#caloriesBrûlées'),

            ('EmpreinteCarbone', 'valeur', 'http://example.org/ontologie_vie_durable#DurabilitéLifestyle', 'http://example.org/ontologie_vie_durable#empreinteCarbone'),

            ('ScoreBienEtre', 'score_physique', 'http://example.org/ontologie_vie_durable#ScoreBienÊtre', 'http://example.org/ontologie_vie_durable#scorePhysique'),
            ('ScoreBienEtre', 'score_nutritionnel', 'http://example.org/ontologie_vie_durable#ScoreBienÊtre', 'http://example.org/ontologie_vie_durable#scoreNutritionnel'),
            ('ScoreBienEtre', 'individu', 'http://example.org/ontologie_vie_durable#ScoreBienÊtre', 'http://example.org/ontologie_vie_durable#individu'),
        ]

        for django_model, django_field, class_uri, prop_uri in mappings_data:
            try:
                rdf_class = RDFClass.objects.get(uri=class_uri)
                rdf_property = RDFProperty.objects.get(uri=prop_uri) if prop_uri else None

                OntologieMapping.objects.get_or_create(
                    django_model=django_model,
                    django_field=django_field,
                    defaults={
                        'rdf_class': rdf_class,
                        'rdf_property': rdf_property,
                    }
                )
            except (RDFClass.DoesNotExist, RDFProperty.DoesNotExist):
                continue

        # Créer quelques individus RDF de test
        individuals_data = [
            ('http://example.org/ontologie_vie_durable#Mustapha', 'Mustapha', 'Exemple d\'individu masculin', 'http://example.org/ontologie_vie_durable#Homme'),
            ('http://example.org/ontologie_vie_durable#Sophie', 'Sophie', 'Exemple d\'individu féminin', 'http://example.org/ontologie_vie_durable#Femme'),
            ('http://example.org/ontologie_vie_durable#Pomme', 'Pomme', 'Exemple d\'aliment fruit', 'http://example.org/ontologie_vie_durable#Fruit'),
            ('http://example.org/ontologie_vie_durable#Brocoli', 'Brocoli', 'Exemple d\'aliment légume', 'http://example.org/ontologie_vie_durable#Légume'),
            ('http://example.org/ontologie_vie_durable#CourseÀPied', 'Course à Pied', 'Exemple d\'exercice extérieur', 'http://example.org/ontologie_vie_durable#Extérieur'),
            ('http://example.org/ontologie_vie_durable#RégimeÉquilibré', 'Régime Équilibré', 'Exemple de régime alimentaire', 'http://example.org/ontologie_vie_durable#RégimeÉquilibré'),
        ]

        for uri, label, comment, class_uri in individuals_data:
            try:
                rdf_class = RDFClass.objects.get(uri=class_uri)
                RDFIndividual.objects.get_or_create(
                    uri=uri,
                    defaults={
                        'label': label,
                        'comment': comment,
                        'rdf_class': rdf_class,
                        'rdf_type': 'Individual'
                    }
                )
            except RDFClass.DoesNotExist:
                continue

        self.stdout.write(
            self.style.SUCCESS(f'Ontologie RDF initialisée avec succès!\n'
                             f'  - {RDFClass.objects.count()} classes créées\n'
                             f'  - {RDFProperty.objects.count()} propriétés créées\n'
                             f'  - {OntologieMapping.objects.count()} mappings créés\n'
                             f'  - {RDFIndividual.objects.count()} individus créés')
        )
