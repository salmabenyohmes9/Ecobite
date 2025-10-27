"""
Connecteur pour Apache Jena Fuseki Server
Intégration RDF/SPARQL avec Fuseki
"""

import requests
from requests.auth import HTTPBasicAuth
import json
from rdflib import Graph
from django.conf import settings


class FusekiConnector:
    """
    Connecteur pour Apache Jena Fuseki Server
    Permet d'exécuter des requêtes SPARQL et de gérer les données RDF
    """
    
    def __init__(self):
        """Initialiser la connexion Fuseki"""
        # Configuration par défaut
        self.fuseki_url = getattr(settings, 'FUSEKI_URL', 'http://localhost:3030')
        self.dataset_name = getattr(settings, 'FUSEKI_DATASET', 'ecobites')
        self.username = getattr(settings, 'FUSEKI_USERNAME', None)
        self.password = getattr(settings, 'FUSEKI_PASSWORD', None)
        
        # URLs d'endpoints
        self.query_endpoint = f"{self.fuseki_url}/{self.dataset_name}/query"
        self.update_endpoint = f"{self.fuseki_url}/{self.dataset_name}/update"
        self.data_endpoint = f"{self.fuseki_url}/{self.dataset_name}/data"
        self.upload_endpoint = f"{self.fuseki_url}/{self.dataset_name}/upload"
        
    def _get_auth(self):
        """Retourner l'authentification si configurée"""
        if self.username and self.password:
            return HTTPBasicAuth(self.username, self.password)
        return None
    
    def is_available(self):
        """
        Vérifier si le serveur Fuseki est disponible
        """
        try:
            response = requests.get(
                f"{self.fuseki_url}/$/ping",
                timeout=2
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def execute_sparql_query(self, query, format='json'):
        """
        Exécuter une requête SPARQL SELECT sur Fuseki
        
        Args:
            query (str): Requête SPARQL
            format (str): Format de sortie ('json', 'xml', 'csv')
            
        Returns:
            dict ou str: Résultats de la requête
        """
        try:
            headers = {
                'Accept': self._get_accept_header(format),
                'Content-Type': 'application/sparql-query'
            }
            
            response = requests.post(
                self.query_endpoint,
                data=query.encode('utf-8'),
                headers=headers,
                auth=self._get_auth(),
                timeout=30
            )
            
            response.raise_for_status()
            
            if format == 'json':
                return response.json()
            else:
                return response.text
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erreur lors de l'exécution de la requête SPARQL: {str(e)}")
    
    def execute_sparql_update(self, update_query):
        """
        Exécuter une requête SPARQL UPDATE (INSERT, DELETE)
        
        Args:
            update_query (str): Requête SPARQL UPDATE
            
        Returns:
            bool: True si succès
        """
        try:
            headers = {
                'Content-Type': 'application/sparql-update'
            }
            
            response = requests.post(
                self.update_endpoint,
                data=update_query.encode('utf-8'),
                headers=headers,
                auth=self._get_auth(),
                timeout=30
            )
            
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erreur lors de l'exécution de la mise à jour SPARQL: {str(e)}")
    
    def upload_rdf_graph(self, graph, graph_uri=None):
        """
        Téléverser un graphe RDF vers Fuseki
        
        Args:
            graph (rdflib.Graph): Graphe RDF à téléverser
            graph_uri (str): URI du graphe (optionnel)
            
        Returns:
            bool: True si succès
        """
        try:
            # Construire une requête INSERT DATA avec tous les triplets
            triples_str = ""
            for s, p, o in graph:
                # Formatter chaque triplet pour SPARQL
                s_str = f"<{s}>" if isinstance(s, type(s)) and str(s).startswith('http') else str(s)
                p_str = f"<{p}>" if isinstance(p, type(p)) and str(p).startswith('http') else str(p)
                
                if isinstance(o, type(o)) and str(o).startswith('http'):
                    o_str = f"<{o}>"
                elif hasattr(o, 'language') and o.language:
                    o_str = f'"{o}"@{o.language}'
                elif hasattr(o, 'datatype') and o.datatype:
                    o_str = f'"{o}"^^<{o.datatype}>'
                else:
                    # Échapper les guillemets
                    o_escaped = str(o).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
                    o_str = f'"{o_escaped}"'
                
                triples_str += f"    {s_str} {p_str} {o_str} .\n"
            
            # Créer la requête INSERT DATA
            update_query = f"""
                INSERT DATA {{
{triples_str}
                }}
            """
            
            # Utiliser l'endpoint UPDATE
            headers = {
                'Content-Type': 'application/sparql-update'
            }
            
            response = requests.post(
                self.update_endpoint,
                data=update_query.encode('utf-8'),
                headers=headers,
                auth=self._get_auth(),
                timeout=120
            )
            
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erreur lors du téléversement du graphe RDF: {str(e)}")
    
    def download_rdf_graph(self, graph_uri=None, format='turtle'):
        """
        Télécharger un graphe RDF depuis Fuseki
        
        Args:
            graph_uri (str): URI du graphe (optionnel, None = graphe par défaut)
            format (str): Format de sortie ('turtle', 'xml', 'json-ld')
            
        Returns:
            rdflib.Graph: Graphe RDF téléchargé
        """
        try:
            headers = {
                'Accept': self._get_rdf_accept_header(format)
            }
            
            params = {}
            if graph_uri:
                params['graph'] = graph_uri
            
            response = requests.get(
                self.data_endpoint,
                headers=headers,
                params=params,
                auth=self._get_auth(),
                timeout=30
            )
            
            response.raise_for_status()
            
            # Créer un nouveau graphe et parser les données
            graph = Graph()
            graph.parse(data=response.text, format=format)
            return graph
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erreur lors du téléchargement du graphe RDF: {str(e)}")
    
    def clear_dataset(self, graph_uri=None):
        """
        Effacer toutes les données d'un dataset ou d'un graphe
        
        Args:
            graph_uri (str): URI du graphe à effacer (None = tout le dataset)
            
        Returns:
            bool: True si succès
        """
        try:
            if graph_uri:
                # Effacer un graphe spécifique
                update_query = f"""
                    CLEAR GRAPH <{graph_uri}>
                """
            else:
                # Effacer tout le dataset
                update_query = "CLEAR ALL"
            
            return self.execute_sparql_update(update_query)
            
        except Exception as e:
            raise Exception(f"Erreur lors de l'effacement: {str(e)}")
    
    def get_dataset_info(self):
        """
        Obtenir des informations sur le dataset
        
        Returns:
            dict: Informations sur le dataset (nombre de triplets, graphes, etc.)
        """
        try:
            # Requête pour compter les triplets
            count_query = """
                SELECT (COUNT(*) AS ?count)
                WHERE {
                    ?s ?p ?o
                }
            """
            
            results = self.execute_sparql_query(count_query)
            
            triples_count = 0
            if results and 'results' in results and 'bindings' in results['results']:
                bindings = results['results']['bindings']
                if bindings and 'count' in bindings[0]:
                    triples_count = int(bindings[0]['count']['value'])
            
            return {
                'dataset_name': self.dataset_name,
                'fuseki_url': self.fuseki_url,
                'triples_count': triples_count,
                'query_endpoint': self.query_endpoint,
                'update_endpoint': self.update_endpoint,
                'status': 'connected'
            }
            
        except Exception as e:
            return {
                'dataset_name': self.dataset_name,
                'fuseki_url': self.fuseki_url,
                'status': 'error',
                'error': str(e)
            }
    
    def _get_accept_header(self, format):
        """Obtenir le header Accept selon le format"""
        formats = {
            'json': 'application/sparql-results+json',
            'xml': 'application/sparql-results+xml',
            'csv': 'text/csv'
        }
        return formats.get(format, 'application/sparql-results+json')
    
    def _get_rdf_accept_header(self, format):
        """Obtenir le header Accept pour les données RDF"""
        formats = {
            'turtle': 'text/turtle',
            'xml': 'application/rdf+xml',
            'json-ld': 'application/ld+json',
            'n3': 'text/n3',
            'nt': 'application/n-triples'
        }
        return formats.get(format, 'text/turtle')
    
    def test_connection(self):
        """
        Tester la connexion à Fuseki avec informations détaillées
        
        Returns:
            dict: Résultat du test avec détails
        """
        result = {
            'available': False,
            'fuseki_url': self.fuseki_url,
            'dataset_name': self.dataset_name,
            'error': None
        }
        
        try:
            # Tester la disponibilité
            if not self.is_available():
                result['error'] = "Serveur Fuseki non disponible"
                return result
            
            result['available'] = True
            
            # Obtenir des informations sur le dataset
            info = self.get_dataset_info()
            result.update(info)
            
            return result
            
        except Exception as e:
            result['error'] = str(e)
            return result


# Instance globale du connecteur
fuseki_connector = FusekiConnector()
