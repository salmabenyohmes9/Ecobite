"""
Exemple de configuration pour Apache Jena Fuseki

Ajoutez ces paramètres à votre fichier settings.py:
"""

# ====================
# Configuration Fuseki
# ====================

# URL du serveur Fuseki (par défaut: http://localhost:3030)
FUSEKI_URL = 'http://localhost:3030'

# Nom du dataset Fuseki
FUSEKI_DATASET = 'ecobites'

# Authentification (optionnel)
FUSEKI_USERNAME = None  # ou 'admin'
FUSEKI_PASSWORD = None  # ou 'your_password'

# Activer l'intégration Fuseki dans l'interface SPARQL
# Si True, les requêtes peuvent être envoyées à Fuseki
# Si False, seulement rdflib local sera utilisé
FUSEKI_ENABLED = False

# Synchronisation automatique avec Fuseki
# Si True, les données seront synchronisées automatiquement au démarrage
FUSEKI_AUTO_SYNC = False

# ====================
# Instructions de démarrage Fuseki
# ====================

"""
1. Télécharger Apache Jena Fuseki:
   https://jena.apache.org/download/index.cgi

2. Extraire l'archive

3. Démarrer Fuseki avec un dataset en mémoire:
   cd apache-jena-fuseki-x.x.x
   ./fuseki-server --update --mem /ecobites

4. Ou avec persistance:
   ./fuseki-server --update --loc=./data /ecobites

5. Vérifier que Fuseki est accessible:
   http://localhost:3030

6. Synchroniser les données depuis Django:
   python manage.py sync_fuseki --action=upload

7. Tester la connexion:
   python manage.py sync_fuseki --action=test
"""
