"""
Commande Django pour synchroniser les données RDF avec Apache Jena Fuseki
"""

from django.core.management.base import BaseCommand
from ontologie.models import rdf_graph
from ontologie.fuseki_connector import fuseki_connector


class Command(BaseCommand):
    help = 'Synchronise les données RDF avec le serveur Apache Jena Fuseki'

    def add_arguments(self, parser):
        parser.add_argument(
            '--action',
            type=str,
            default='upload',
            choices=['upload', 'download', 'test', 'info', 'clear'],
            help='Action à effectuer: upload (envoyer), download (télécharger), test (tester connexion), info (informations), clear (effacer)'
        )
        
        parser.add_argument(
            '--force',
            action='store_true',
            help='Forcer la synchronisation sans confirmation'
        )

    def handle(self, *args, **options):
        action = options['action']
        force = options['force']

        self.stdout.write(self.style.SUCCESS('=== Synchronisation Fuseki ===\n'))

        # Tester la connexion d'abord
        if action != 'test':
            self.stdout.write('Test de connexion au serveur Fuseki...')
            test_result = fuseki_connector.test_connection()
            
            if not test_result['available']:
                self.stdout.write(self.style.ERROR(
                    f'\nErreur: Serveur Fuseki non disponible'
                ))
                self.stdout.write(self.style.ERROR(
                    f'   URL: {test_result["fuseki_url"]}'
                ))
                self.stdout.write(self.style.ERROR(
                    f'   Erreur: {test_result.get("error", "Connexion impossible")}'
                ))
                self.stdout.write(self.style.WARNING(
                    '\nAssurez-vous que Fuseki est démarré sur http://localhost:3030'
                ))
                return
            
            self.stdout.write(self.style.SUCCESS('[OK] Connexion réussie\n'))

        # Exécuter l'action demandée
        if action == 'upload':
            self.upload_to_fuseki(force)
        elif action == 'download':
            self.download_from_fuseki(force)
        elif action == 'test':
            self.test_fuseki_connection()
        elif action == 'info':
            self.show_fuseki_info()
        elif action == 'clear':
            self.clear_fuseki_dataset(force)

    def upload_to_fuseki(self, force):
        """Téléverser les données locales vers Fuseki"""
        self.stdout.write('\n>>> Téléversement des données vers Fuseki...')
        
        # Compter les triplets locaux
        local_count = len(rdf_graph)
        self.stdout.write(f'   Triplets locaux: {local_count}')
        
        if local_count == 0:
            self.stdout.write(self.style.WARNING(
                '\nATTENTION: Aucune donnée locale à téléverser'
            ))
            return
        
        if not force:
            confirm = input('\nContinuer le téléversement? (o/n): ')
            if confirm.lower() != 'o':
                self.stdout.write(self.style.WARNING('Annulé'))
                return
        
        try:
            # Téléverser le graphe
            fuseki_connector.upload_rdf_graph(rdf_graph)
            
            self.stdout.write(self.style.SUCCESS(
                f'\n[OK] Données téléversées avec succès!'
            ))
            self.stdout.write(f'   {local_count} triplets envoyés à Fuseki')
            
            # Vérifier
            info = fuseki_connector.get_dataset_info()
            self.stdout.write(f'   Triplets sur Fuseki: {info.get("triples_count", "?")}')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\nERREUR lors du téléversement: {str(e)}'
            ))

    def download_from_fuseki(self, force):
        """Télécharger les données depuis Fuseki vers local"""
        self.stdout.write('\n>>> Téléchargement des données depuis Fuseki...')
        
        # Obtenir le nombre de triplets sur Fuseki
        info = fuseki_connector.get_dataset_info()
        fuseki_count = info.get('triples_count', 0)
        local_count = len(rdf_graph)
        
        self.stdout.write(f'   Triplets sur Fuseki: {fuseki_count}')
        self.stdout.write(f'   Triplets locaux actuels: {local_count}')
        
        if fuseki_count == 0:
            self.stdout.write(self.style.WARNING(
                '\nATTENTION: Aucune donnée sur Fuseki à télécharger'
            ))
            return
        
        if not force and local_count > 0:
            self.stdout.write(self.style.WARNING(
                '\nATTENTION: Les données locales existantes seront remplacées!'
            ))
            confirm = input('Continuer? (o/n): ')
            if confirm.lower() != 'o':
                self.stdout.write(self.style.WARNING('Annulé'))
                return
        
        try:
            # Télécharger le graphe
            downloaded_graph = fuseki_connector.download_rdf_graph()
            
            # Remplacer le graphe local
            rdf_graph.remove((None, None, None))  # Effacer tout
            for triple in downloaded_graph:
                rdf_graph.add(triple)
            
            self.stdout.write(self.style.SUCCESS(
                f'\n[OK] Données téléchargées avec succès!'
            ))
            self.stdout.write(f'   {len(rdf_graph)} triplets maintenant disponibles localement')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\nERREUR lors du téléchargement: {str(e)}'
            ))

    def test_fuseki_connection(self):
        """Tester la connexion à Fuseki"""
        self.stdout.write('\n*** Test de connexion au serveur Fuseki...\n')
        
        result = fuseki_connector.test_connection()
        
        if result['available']:
            self.stdout.write(self.style.SUCCESS('[OK] Serveur Fuseki disponible'))
            self.stdout.write(f'   URL: {result["fuseki_url"]}')
            self.stdout.write(f'   Dataset: {result["dataset_name"]}')
            
            if 'triples_count' in result:
                self.stdout.write(f'   Triplets: {result["triples_count"]}')
            
            self.stdout.write(f'   Endpoint Query: {result.get("query_endpoint", "N/A")}')
            self.stdout.write(f'   Endpoint Update: {result.get("update_endpoint", "N/A")}')
            
            self.stdout.write(self.style.SUCCESS('\n[OK] Test réussi!'))
        else:
            self.stdout.write(self.style.ERROR('[ERREUR] Serveur Fuseki non disponible'))
            self.stdout.write(f'   URL: {result["fuseki_url"]}')
            if result.get('error'):
                self.stdout.write(f'   Erreur: {result["error"]}')
            
            self.stdout.write(self.style.WARNING(
                '\nAssurez-vous que:'
            ))
            self.stdout.write('   1. Fuseki est installé')
            self.stdout.write('   2. Fuseki est démarré: fuseki-server --update --mem /ecobites')
            self.stdout.write('   3. Le dataset "ecobites" est créé')

    def show_fuseki_info(self):
        """Afficher les informations sur le dataset Fuseki"""
        self.stdout.write('\n>>> Informations sur le dataset Fuseki...\n')
        
        try:
            info = fuseki_connector.get_dataset_info()
            local_count = len(rdf_graph)
            
            self.stdout.write(f'Dataset: {info["dataset_name"]}')
            self.stdout.write(f'URL Fuseki: {info["fuseki_url"]}')
            self.stdout.write(f'Endpoint Query: {info["query_endpoint"]}')
            self.stdout.write(f'Endpoint Update: {info["update_endpoint"]}')
            self.stdout.write(f'\nTriplets sur Fuseki: {info.get("triples_count", 0)}')
            self.stdout.write(f'Triplets locaux: {local_count}')
            
            diff = info.get("triples_count", 0) - local_count
            if diff > 0:
                self.stdout.write(self.style.WARNING(
                    f'\nATTENTION: Fuseki a {diff} triplets de plus que local'
                ))
                self.stdout.write('   Exécutez: python manage.py sync_fuseki --action=download')
            elif diff < 0:
                self.stdout.write(self.style.WARNING(
                    f'\nATTENTION: Local a {abs(diff)} triplets de plus que Fuseki'
                ))
                self.stdout.write('   Exécutez: python manage.py sync_fuseki --action=upload')
            else:
                self.stdout.write(self.style.SUCCESS(
                    '\n[OK] Local et Fuseki sont synchronisés'
                ))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\nERREUR: {str(e)}'
            ))

    def clear_fuseki_dataset(self, force):
        """Effacer toutes les données du dataset Fuseki"""
        self.stdout.write(self.style.WARNING(
            '\nATTENTION: Cette action va effacer TOUTES les données sur Fuseki!'
        ))
        
        if not force:
            confirm = input('\nÊtes-vous sûr? Tapez "EFFACER" pour confirmer: ')
            if confirm != 'EFFACER':
                self.stdout.write(self.style.WARNING('Annulé'))
                return
        
        try:
            fuseki_connector.clear_dataset()
            self.stdout.write(self.style.SUCCESS(
                '\n[OK] Dataset Fuseki effacé avec succès'
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\nERREUR lors de l\'effacement: {str(e)}'
            ))
