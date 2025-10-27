from django.core.management.base import BaseCommand
from django.apps import apps
from ontologie.models import rdf_graph, ECOBITE
from rdflib import URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL

class Command(BaseCommand):
    help = 'Synchronise les données Django avec le graphe RDF'

    def handle(self, *args, **options):
        self.stdout.write('Début de la synchronisation Django -> RDF...')
        
        # Sync DurabilitéLifestyle
        self.sync_durabilite_lifestyle()
        
        # Sync RoutineQuotidienne
        self.sync_routine_quotidienne()
        
        # Sync Individuals from userprofil
        self.sync_individuals()
        
        # Sync Aliments
        self.sync_aliments()
        
        # Sync ActivityExercice entities
        self.sync_type_exercices()
        self.sync_activite_exercices()
        
        # Sync RecommandationScore entities
        self.sync_scores_bien_etre()
        self.sync_plans_exercices()
        self.sync_plans_nutritionnels()
        self.sync_plans_durables()
        self.sync_recommandations_hybrides()
        
        # Sync additional AlimentationNutrition entities
        self.sync_nutriments_essentiels()
        self.sync_regimes_alimentaires()
        self.sync_equilibres_nutritifs()
        
        # Sync durabiliteImparctEnvironnement entities
        self.sync_empreintes_carbone()
        self.sync_saisonnalites()
        
        # Save RDF graph
        self.save_rdf_graph()
        
        self.stdout.write(
            self.style.SUCCESS('Synchronisation terminée avec succès!')
        )

    def sync_durabilite_lifestyle(self):
        """Synchronise les données DurabilitéLifestyle"""
        try:
            DurabilitéLifestyle = apps.get_model('AlimentationNutrition', 'DurabilitéLifestyle')
            
            self.stdout.write('Synchronisation DurabilitéLifestyle...')
            
            # Clear existing durability data
            for s, p, o in list(rdf_graph.triples((None, RDF.type, ECOBITE.DurabilitéLifestyle))):
                rdf_graph.remove((s, None, None))
            
            for durabilite in DurabilitéLifestyle.objects.all():
                # Create URI for this durability item
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{durabilite.nom.replace(" ", "")}')
                
                # Add basic RDF data
                rdf_graph.add((uri, RDF.type, ECOBITE.DurabilitéLifestyle))
                rdf_graph.add((uri, RDFS.label, Literal(durabilite.nom)))
                rdf_graph.add((uri, RDFS.comment, Literal(durabilite.description or "")))
                
                # Add specific properties
                rdf_graph.add((uri, ECOBITE.empreinteCarbone, Literal(durabilite.empreinte_carbone, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.saisonnalité, Literal(durabilite.saisonnalite)))
                
                # Add type-specific class
                if durabilite.type_durabilite == 'aliments_saison':
                    rdf_graph.add((uri, RDF.type, ECOBITE.AlimentsDeSaison))
                elif durabilite.type_durabilite == 'faible_empreinte':
                    rdf_graph.add((uri, RDF.type, ECOBITE.FaibleEmpreinteCarbone))
                
            self.stdout.write(f'  -> {DurabilitéLifestyle.objects.count()} éléments de durabilité synchronisés')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync durabilité: {e}')

    def sync_routine_quotidienne(self):
        """Synchronise les données RoutineQuotidienne"""
        try:
            RoutineQuotidienne = apps.get_model('AlimentationNutrition', 'RoutineQuotidienne')
            
            self.stdout.write('Synchronisation RoutineQuotidienne...')
            
            # Clear existing routine data
            for s, p, o in list(rdf_graph.triples((None, RDF.type, ECOBITE.RoutineQuotidienne))):
                rdf_graph.remove((s, None, None))
            
            for routine in RoutineQuotidienne.objects.all():
                # Create URI for this routine
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{routine.nom.replace(" ", "")}')
                
                # Add basic RDF data
                rdf_graph.add((uri, RDF.type, ECOBITE.RoutineQuotidienne))
                rdf_graph.add((uri, RDFS.label, Literal(routine.nom)))
                rdf_graph.add((uri, RDFS.comment, Literal(routine.description or "")))
                
                # Add routine properties
                rdf_graph.add((uri, ECOBITE.duréeExerciceQuotidien, Literal(routine.duree, datatype=XSD.integer)))
                rdf_graph.add((uri, ECOBITE.fréquence, Literal(routine.frequence)))
                
                if routine.jour_semaine:
                    rdf_graph.add((uri, ECOBITE.jourSemaine, Literal(routine.jour_semaine)))
                
                # Link to associated durability
                if routine.durabilite:
                    durabilite_uri = URIRef(f'http://example.org/ontologie_vie_durable#{routine.durabilite.nom.replace(" ", "")}')
                    rdf_graph.add((uri, ECOBITE.associéÀ, durabilite_uri))
                
            self.stdout.write(f'  -> {RoutineQuotidienne.objects.count()} routines synchronisées')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync routines: {e}')

    def sync_individuals(self):
        """Synchronise les individus depuis userprofil"""
        try:
            Individu = apps.get_model('userprofil', 'Individu')
            
            self.stdout.write('Synchronisation Individus...')
            
            # Clear existing individual data (keep our test data for now)
            # We'll only add new individuals from Django
            
            for individu in Individu.objects.all():
                # Create URI for this individual
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{individu.user.username}{individu.nom}'.replace(" ", ""))
                
                # Check if already exists
                if (uri, RDF.type, None) in rdf_graph:
                    continue  # Skip if already exists
                
                # Add basic RDF data
                if individu.sexe == 'homme':
                    rdf_graph.add((uri, RDF.type, ECOBITE.Homme))
                else:
                    rdf_graph.add((uri, RDF.type, ECOBITE.Femme))
                
                rdf_graph.add((uri, RDFS.label, Literal(f"{individu.user.username} {individu.nom}")))
                
                # Add individual properties
                if individu.age:
                    rdf_graph.add((uri, ECOBITE.âge, Literal(individu.age, datatype=XSD.integer)))
                if individu.poids:
                    rdf_graph.add((uri, ECOBITE.poids, Literal(individu.poids, datatype=XSD.float)))
                if individu.taille:
                    rdf_graph.add((uri, ECOBITE.taille, Literal(individu.taille, datatype=XSD.float)))
                if individu.sexe:
                    rdf_graph.add((uri, ECOBITE.sexe, Literal(individu.sexe)))
                if individu.objectif_sante:
                    rdf_graph.add((uri, ECOBITE.objectifSanté, Literal(individu.objectif_sante)))
                
            self.stdout.write(f'  -> {Individu.objects.count()} individus traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync individus: {e}')

    def sync_aliments(self):
        """Synchronise les aliments"""
        try:
            Aliment = apps.get_model('AlimentationNutrition', 'Aliment')
            
            self.stdout.write('Synchronisation Aliments...')
            
            for aliment in Aliment.objects.all():
                # Create URI for this aliment
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{aliment.nom.replace(" ", "")}')
                
                # Check if already exists
                if (uri, RDF.type, ECOBITE.Aliment) in rdf_graph:
                    continue  # Skip if already exists
                
                # Add basic RDF data
                rdf_graph.add((uri, RDF.type, ECOBITE.Aliment))
                rdf_graph.add((uri, RDFS.label, Literal(aliment.nom)))
                
                # Add nutritional properties
                rdf_graph.add((uri, ECOBITE.caloriesAliment, Literal(aliment.calories_aliment, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.protéines, Literal(aliment.proteines, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.glucides, Literal(aliment.glucides, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.lipides, Literal(aliment.lipides, datatype=XSD.float)))
                
                # Add category-specific subclass
                if aliment.categorie == 'viande_poisson':
                    rdf_graph.add((uri, RDF.type, ECOBITE.ViandePoisson))
                elif aliment.categorie == 'produit_laitier':
                    rdf_graph.add((uri, RDF.type, ECOBITE.ProduitLaitier))
                
            self.stdout.write(f'  -> {Aliment.objects.count()} aliments traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync aliments: {e}')

    def sync_type_exercices(self):
        """Synchronise les TypeExercice"""
        try:
            TypeExercice = apps.get_model('ActivityExercice', 'TypeExercice')
            
            self.stdout.write('Synchronisation TypeExercice...')
            
            for exercice in TypeExercice.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{exercice.nom.replace(" ", "")}Type')
                
                if (uri, RDF.type, ECOBITE.TypeExercice) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.TypeExercice))
                rdf_graph.add((uri, RDFS.label, Literal(exercice.nom)))
                rdf_graph.add((uri, ECOBITE.typeExercice, Literal(exercice.type_exercice)))
                if exercice.description:
                    rdf_graph.add((uri, RDFS.comment, Literal(exercice.description)))
            
            self.stdout.write(f'  -> {TypeExercice.objects.count()} types d\'exercice traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync TypeExercice: {e}')

    def sync_activite_exercices(self):
        """Synchronise les ActiviteExercice"""
        try:
            ActiviteExercice = apps.get_model('ActivityExercice', 'ActiviteExercice')
            
            self.stdout.write('Synchronisation ActiviteExercice...')
            
            for activite in ActiviteExercice.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{activite.individu.nom}{activite.type_exercice.nom}Activite'.replace(" ", ""))
                
                if (uri, RDF.type, ECOBITE.ActiviteExercice) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.ActiviteExercice))
                rdf_graph.add((uri, RDFS.label, Literal(f"{activite.individu.nom} - {activite.type_exercice.nom}")))
                rdf_graph.add((uri, ECOBITE.duréeExercice, Literal(activite.duree_exercice, datatype=XSD.integer)))
                rdf_graph.add((uri, ECOBITE.intensitéExercice, Literal(activite.intensite_exercice)))
                rdf_graph.add((uri, ECOBITE.caloriesBrûlées, Literal(activite.calories_brulées, datatype=XSD.float)))
                
                # Link to individual and exercise type
                individu_uri = URIRef(f'http://example.org/ontologie_vie_durable#{activite.individu.user.username}{activite.individu.nom}'.replace(" ", ""))
                exercice_uri = URIRef(f'http://example.org/ontologie_vie_durable#{activite.type_exercice.nom.replace(" ", "")}Type')
                rdf_graph.add((uri, ECOBITE.effectuéPar, individu_uri))
                rdf_graph.add((uri, ECOBITE.utilise, exercice_uri))
            
            self.stdout.write(f'  -> {ActiviteExercice.objects.count()} activités d\'exercice traitées')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync ActiviteExercice: {e}')

    def sync_scores_bien_etre(self):
        """Synchronise les ScoreBienEtre"""
        try:
            ScoreBienEtre = apps.get_model('RecommandationScore', 'ScoreBienEtre')
            
            self.stdout.write('Synchronisation ScoreBienEtre...')
            
            for score in ScoreBienEtre.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#Score{score.individu.nom}'.replace(" ", ""))
                
                if (uri, RDF.type, ECOBITE.ScoreBienÊtre) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.ScoreBienÊtre))
                rdf_graph.add((uri, RDFS.label, Literal(f"Score de {score.individu.nom}")))
                rdf_graph.add((uri, ECOBITE.scorePhysique, Literal(score.score_physique, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.scoreNutritionnel, Literal(score.score_nutritionnel, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.scoreTotal, Literal(score.score_total, datatype=XSD.float)))
                
                # Link to individual
                individu_uri = URIRef(f'http://example.org/ontologie_vie_durable#{score.individu.user.username}{score.individu.nom}'.replace(" ", ""))
                rdf_graph.add((uri, ECOBITE.appartientÀ, individu_uri))
            
            self.stdout.write(f'  -> {ScoreBienEtre.objects.count()} scores de bien-être traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync ScoreBienEtre: {e}')

    def sync_plans_exercices(self):
        """Synchronise les PlanExercice"""
        try:
            PlanExercice = apps.get_model('RecommandationScore', 'PlanExercice')
            
            self.stdout.write('Synchronisation PlanExercice...')
            
            for plan in PlanExercice.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{plan.nom.replace(" ", "")}')
                
                if (uri, RDF.type, ECOBITE.PlanExercice) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.PlanExercice))
                rdf_graph.add((uri, RDFS.label, Literal(plan.nom)))
                rdf_graph.add((uri, ECOBITE.description, Literal(plan.description)))
                rdf_graph.add((uri, ECOBITE.duréeSemaine, Literal(plan.duree_semaine, datatype=XSD.integer)))
                rdf_graph.add((uri, ECOBITE.niveauPhysiqueRecommandé, Literal(plan.niveau_physique_recommandé)))
            
            self.stdout.write(f'  -> {PlanExercice.objects.count()} plans d\'exercice traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync PlanExercice: {e}')

    def sync_plans_nutritionnels(self):
        """Synchronise les PlanNutritionnel"""
        try:
            PlanNutritionnel = apps.get_model('RecommandationScore', 'PlanNutritionnel')
            
            self.stdout.write('Synchronisation PlanNutritionnel...')
            
            for plan in PlanNutritionnel.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{plan.nom.replace(" ", "")}')
                
                if (uri, RDF.type, ECOBITE.PlanNutritionnel) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.PlanNutritionnel))
                rdf_graph.add((uri, RDFS.label, Literal(plan.nom)))
                rdf_graph.add((uri, ECOBITE.description, Literal(plan.description)))
                rdf_graph.add((uri, ECOBITE.objectif, Literal(plan.objectif)))
                rdf_graph.add((uri, ECOBITE.apportCaloriqueJournalier, Literal(plan.apport_calorique_journalier, datatype=XSD.float)))
            
            self.stdout.write(f'  -> {PlanNutritionnel.objects.count()} plans nutritionnels traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync PlanNutritionnel: {e}')

    def sync_plans_durables(self):
        """Synchronise les PlanDurable"""
        try:
            PlanDurable = apps.get_model('RecommandationScore', 'PlanDurable')
            
            self.stdout.write('Synchronisation PlanDurable...')
            
            for plan in PlanDurable.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{plan.nom.replace(" ", "")}')
                
                if (uri, RDF.type, ECOBITE.PlanDurable) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.PlanDurable))
                rdf_graph.add((uri, RDFS.label, Literal(plan.nom)))
                rdf_graph.add((uri, ECOBITE.description, Literal(plan.description)))
                rdf_graph.add((uri, ECOBITE.réductionEmpreinte, Literal(plan.reduction_empreinte, datatype=XSD.float)))
            
            self.stdout.write(f'  -> {PlanDurable.objects.count()} plans durables traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync PlanDurable: {e}')

    def sync_recommandations_hybrides(self):
        """Synchronise les RecommandationHybride"""
        try:
            RecommandationHybride = apps.get_model('RecommandationScore', 'RecommandationHybride')
            
            self.stdout.write('Synchronisation RecommandationHybride...')
            
            for reco in RecommandationHybride.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#Reco{reco.individu.nom}{reco.id}'.replace(" ", ""))
                
                if (uri, RDF.type, ECOBITE.RecommandationHybride) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.RecommandationHybride))
                rdf_graph.add((uri, RDFS.label, Literal(f"Recommandation pour {reco.individu.nom}")))
                rdf_graph.add((uri, ECOBITE.priorité, Literal(reco.priorite, datatype=XSD.integer)))
                
                # Link to individual and plans
                individu_uri = URIRef(f'http://example.org/ontologie_vie_durable#{reco.individu.user.username}{reco.individu.nom}'.replace(" ", ""))
                rdf_graph.add((uri, ECOBITE.recommandéPour, individu_uri))
            
            self.stdout.write(f'  -> {RecommandationHybride.objects.count()} recommandations hybrides traitées')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync RecommandationHybride: {e}')

    def sync_nutriments_essentiels(self):
        """Synchronise les NutrimentEssentiel"""
        try:
            NutrimentEssentiel = apps.get_model('AlimentationNutrition', 'NutrimentEssentiel')
            
            self.stdout.write('Synchronisation NutrimentEssentiel...')
            
            for nutriment in NutrimentEssentiel.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{nutriment.nom.replace(" ", "")}')
                
                if (uri, RDF.type, ECOBITE.NutrimentEssentiel) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.NutrimentEssentiel))
                rdf_graph.add((uri, RDFS.label, Literal(nutriment.nom)))
                rdf_graph.add((uri, ECOBITE.typeNutriment, Literal(nutriment.type_nutriment)))
                if nutriment.description:
                    rdf_graph.add((uri, ECOBITE.description, Literal(nutriment.description)))
            
            self.stdout.write(f'  -> {NutrimentEssentiel.objects.count()} nutriments essentiels traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync NutrimentEssentiel: {e}')

    def sync_regimes_alimentaires(self):
        """Synchronise les RegimeAlimentaire"""
        try:
            RegimeAlimentaire = apps.get_model('AlimentationNutrition', 'RegimeAlimentaire')
            
            self.stdout.write('Synchronisation RegimeAlimentaire...')
            
            for regime in RegimeAlimentaire.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#{regime.nom.replace(" ", "")}')
                
                if (uri, RDF.type, ECOBITE.RegimeAlimentaire) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.RegimeAlimentaire))
                rdf_graph.add((uri, RDFS.label, Literal(regime.nom)))
                rdf_graph.add((uri, ECOBITE.typeRegime, Literal(regime.type_regime)))
                rdf_graph.add((uri, ECOBITE.description, Literal(regime.description)))
                
                # Link to recommended aliments
                for aliment in regime.aliments_recommandes.all():
                    aliment_uri = URIRef(f'http://example.org/ontologie_vie_durable#{aliment.nom.replace(" ", "")}')
                    rdf_graph.add((uri, ECOBITE.recommande, aliment_uri))
            
            self.stdout.write(f'  -> {RegimeAlimentaire.objects.count()} régimes alimentaires traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync RegimeAlimentaire: {e}')

    def sync_equilibres_nutritifs(self):
        """Synchronise les EquilibreNutritif"""
        try:
            EquilibreNutritif = apps.get_model('AlimentationNutrition', 'EquilibreNutritif')
            
            self.stdout.write('Synchronisation EquilibreNutritif...')
            
            for equilibre in EquilibreNutritif.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#Equilibre{equilibre.id}')
                
                if (uri, RDF.type, ECOBITE.ÉquilibreNutritif) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.ÉquilibreNutritif))
                rdf_graph.add((uri, RDFS.label, Literal(f"Équilibre nutritif {equilibre.id}")))
                rdf_graph.add((uri, ECOBITE.apportÉnergétique, Literal(equilibre.apport_energetique, datatype=XSD.float)))
                rdf_graph.add((uri, ECOBITE.apportQuotidienRecommandé, Literal(equilibre.apport_quotidien_recommandé)))
                rdf_graph.add((uri, ECOBITE.apportMicroNutriments, Literal(equilibre.apport_micro_nutriments)))
                
                # Link to individual via alimentation
                if equilibre.alimentation and equilibre.alimentation.individu:
                    individu_uri = URIRef(f'http://example.org/ontologie_vie_durable#{equilibre.alimentation.individu.user.username}{equilibre.alimentation.individu.nom}'.replace(" ", ""))
                    rdf_graph.add((uri, ECOBITE.appartientÀ, individu_uri))
            
            self.stdout.write(f'  -> {EquilibreNutritif.objects.count()} équilibres nutritifs traités')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync EquilibreNutritif: {e}')

    def sync_empreintes_carbone(self):
        """Synchronise les EmpreinteCarbone"""
        try:
            EmpreinteCarbone = apps.get_model('durabiliteImparctEnvironnement', 'EmpreinteCarbone')
            
            self.stdout.write('Synchronisation EmpreinteCarbone...')
            
            for empreinte in EmpreinteCarbone.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#Empreinte{empreinte.aliment.nom}'.replace(" ", ""))
                
                if (uri, RDF.type, ECOBITE.EmpreinteCarbone) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.EmpreinteCarbone))
                rdf_graph.add((uri, RDFS.label, Literal(f"Empreinte {empreinte.aliment.nom}")))
                rdf_graph.add((uri, ECOBITE.valeur, Literal(empreinte.valeur, datatype=XSD.float)))
                if empreinte.description:
                    rdf_graph.add((uri, ECOBITE.description, Literal(empreinte.description)))
                
                # Link to aliment
                aliment_uri = URIRef(f'http://example.org/ontologie_vie_durable#{empreinte.aliment.nom.replace(" ", "")}')
                rdf_graph.add((uri, ECOBITE.concerne, aliment_uri))
            
            self.stdout.write(f'  -> {EmpreinteCarbone.objects.count()} empreintes carbone traitées')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync EmpreinteCarbone: {e}')

    def sync_saisonnalites(self):
        """Synchronise les Saisonnalite"""
        try:
            Saisonnalite = apps.get_model('durabiliteImparctEnvironnement', 'Saisonnalite')
            
            self.stdout.write('Synchronisation Saisonnalite...')
            
            for saison in Saisonnalite.objects.all():
                uri = URIRef(f'http://example.org/ontologie_vie_durable#Saison{saison.aliment.nom}{saison.saison}'.replace(" ", ""))
                
                if (uri, RDF.type, ECOBITE.Saisonnalité) in rdf_graph:
                    continue
                
                rdf_graph.add((uri, RDF.type, ECOBITE.Saisonnalité))
                rdf_graph.add((uri, RDFS.label, Literal(f"{saison.aliment.nom} - {saison.get_saison_display()}")))
                rdf_graph.add((uri, ECOBITE.saison, Literal(saison.saison)))
                rdf_graph.add((uri, ECOBITE.moisDébut, Literal(saison.mois_debut, datatype=XSD.integer)))
                rdf_graph.add((uri, ECOBITE.moisFin, Literal(saison.mois_fin, datatype=XSD.integer)))
                
                # Link to aliment
                aliment_uri = URIRef(f'http://example.org/ontologie_vie_durable#{saison.aliment.nom.replace(" ", "")}')
                rdf_graph.add((uri, ECOBITE.concerne, aliment_uri))
            
            self.stdout.write(f'  -> {Saisonnalite.objects.count()} saisonnalités traitées')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sync Saisonnalite: {e}')

    def save_rdf_graph(self):
        """Sauvegarde le graphe RDF"""
        try:
            import os
            from django.conf import settings
            
            rdf_file = os.path.join(settings.BASE_DIR, 'ontologie', 'ontology.rdf')
            rdf_graph.serialize(destination=rdf_file, format='xml')
            
            self.stdout.write(f'Graphe RDF sauvegardé: {len(rdf_graph)} triples')
            
        except Exception as e:
            self.stdout.write(f'Erreur lors de la sauvegarde: {e}')
