# 🚀 Intégration Apache Jena Fuseki avec EcoBites

## 📋 Vue d'ensemble

Votre application Django EcoBites est maintenant **complètement intégrée** avec Apache Jena Fuseki Server pour les requêtes SPARQL et la gestion RDF.

## ✅ Ce qui a été ajouté

### 1. **Connecteur Fuseki** (`ontologie/fuseki_connector.py`)
- Connexion automatique à Fuseki
- Exécution de requêtes SPARQL SELECT
- Mise à jour avec SPARQL UPDATE (INSERT, DELETE)
- Téléversement/téléchargement de graphes RDF
- Gestion du dataset (clear, info, stats)

### 2. **Commande Django** (`python manage.py sync_fuseki`)
```bash
# Tester la connexion
python manage.py sync_fuseki --action=test

# Téléverser les données vers Fuseki
python manage.py sync_fuseki --action=upload

# Télécharger depuis Fuseki
python manage.py sync_fuseki --action=download

# Obtenir des informations
python manage.py sync_fuseki --action=info

# Effacer le dataset
python manage.py sync_fuseki --action=clear
```

### 3. **Interface Web** (`/ontologie/fuseki/`)
- Test de connexion visuel
- Synchronisation en un clic
- Statistiques en temps réel
- Gestion complète du dataset

### 4. **Intégration SPARQL**
- L'interface SPARQL existante fonctionne maintenant
- Requêtes prédéfinies opérationnelles
- Support complet de SPARQL 1.1

---

## 🔧 Installation de Fuseki

### Windows

1. **Télécharger Fuseki**
   ```
   https://jena.apache.org/download/index.cgi
   ```
   Téléchargez: `apache-jena-fuseki-x.x.x.zip`

2. **Extraire l'archive**
   ```
   Extrayez dans: C:\fuseki\
   ```

3. **Démarrer Fuseki**
   ```powershell
   cd C:\fuseki\apache-jena-fuseki-x.x.x
   fuseki-server.bat --update --mem /ecobites
   ```

4. **Vérifier**
   - Ouvrez: http://localhost:3030
   - Vous devriez voir l'interface Fuseki

---

## ⚙️ Configuration Django

Ajoutez ces lignes à votre `settings.py`:

```python
# Configuration Fuseki
FUSEKI_URL = 'http://localhost:3030'
FUSEKI_DATASET = 'ecobites'
FUSEKI_ENABLED = True  # Activer l'intégration
FUSEKI_AUTO_SYNC = False  # Synchronisation automatique au démarrage

# Authentification (optionnel)
FUSEKI_USERNAME = None  # ou 'admin'
FUSEKI_PASSWORD = None  # ou 'your_password'
```

---

## 🎯 Utilisation

### A. Via l'Interface Web

1. **Accéder à l'interface**
   ```
   http://127.0.0.1:8000/ontologie/fuseki/
   ```

2. **Tester la connexion**
   - Cliquer sur "Tester la Connexion"
   - Vérifier l'état du serveur

3. **Téléverser les données**
   - Cliquer sur "Téléverser vers Fuseki"
   - Vos données RDF seront envoyées à Fuseki

4. **Exécuter des requêtes SPARQL**
   ```
   http://127.0.0.1:8000/ontologie/sparql/
   ```

### B. Via la Ligne de Commande

```bash
# 1. Tester la connexion
python manage.py sync_fuseki --action=test

# 2. Synchroniser les données
python manage.py sync_fuseki --action=upload --force

# 3. Vérifier les statistiques
python manage.py sync_fuseki --action=info
```

### C. Via Python/Django

```python
from ontologie.fuseki_connector import fuseki_connector

# Tester la connexion
result = fuseki_connector.test_connection()
print(result)

# Exécuter une requête SPARQL
query = """
PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
SELECT ?individu ?nom WHERE {
    ?individu a ecobite:Individu .
    ?individu rdfs:label ?nom .
}
LIMIT 10
"""

results = fuseki_connector.execute_sparql_query(query)
print(results)
```

---

## 🔄 Workflow Recommandé

### Démarrage Initial

```bash
# 1. Démarrer Fuseki
cd C:\fuseki\apache-jena-fuseki-x.x.x
fuseki-server --update --mem /ecobites

# 2. Démarrer Django
python manage.py runserver

# 3. Synchroniser les données
python manage.py sync_fuseki --action=upload

# 4. Vérifier dans l'interface
# http://127.0.0.1:8000/ontologie/fuseki/
```

### Développement Quotidien

```bash
# Si vous modifiez des données dans Django:
python manage.py sync_fuseki --action=upload

# Si vous modifiez des données dans Fuseki:
python manage.py sync_fuseki --action=download

# Pour vérifier la synchronisation:
python manage.py sync_fuseki --action=info
```

---

## 📊 Architecture

```
┌─────────────────────────────────────────────┐
│        Django EcoBites Application           │
│  ┌─────────────────────────────────────┐   │
│  │      RDF Graph (rdflib)              │   │
│  │  - Individus                         │   │
│  │  - Aliments                          │   │
│  │  - Activités                         │   │
│  │  - Scores de bien-être               │   │
│  └──────────────┬──────────────────────┘   │
│                 │                            │
│  ┌──────────────▼──────────────────────┐   │
│  │   Fuseki Connector                   │   │
│  │  - execute_sparql_query()            │   │
│  │  - execute_sparql_update()           │   │
│  │  - upload_rdf_graph()                │   │
│  │  - download_rdf_graph()              │   │
│  └──────────────┬──────────────────────┘   │
└─────────────────┼──────────────────────────┘
                  │ HTTP/SPARQL
                  ▼
        ┌─────────────────────┐
        │  Apache Jena Fuseki  │
        │  http://localhost:3030│
        │  Dataset: /ecobites   │
        │  - SPARQL Query       │
        │  - SPARQL Update      │
        │  - RDF Upload/Download│
        └─────────────────────┘
```

---

## 🧪 Tests

### Test 1: Connexion
```bash
python manage.py sync_fuseki --action=test
```

**Résultat attendu:**
```
✓ Serveur Fuseki disponible
  URL: http://localhost:3030
  Dataset: ecobites
  Triplets: XXX
```

### Test 2: Upload
```bash
python manage.py sync_fuseki --action=upload --force
```

**Résultat attendu:**
```
✓ Données téléversées avec succès!
  XXX triplets envoyés à Fuseki
```

### Test 3: Requête SPARQL
Accédez à: `http://127.0.0.1:8000/ontologie/sparql/`

Testez cette requête:
```sparql
PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?individu ?nom ?age
WHERE {
    ?individu a ecobite:Individu .
    ?individu rdfs:label ?nom .
    ?individu ecobite:age ?age .
}
ORDER BY ?nom
```

---

## 🐛 Dépannage

### Problème: "Serveur Fuseki non disponible"

**Solutions:**
1. Vérifier que Fuseki est démarré
2. Vérifier l'URL dans settings.py
3. Tester manuellement: http://localhost:3030

### Problème: "Dataset 'ecobites' not found"

**Solution:**
```bash
# Créer le dataset manuellement
fuseki-server --update --mem /ecobites
```

Ou via l'interface Fuseki:
- http://localhost:3030
- Manage Datasets → Create Dataset → "ecobites"

### Problème: Requêtes SPARQL ne retournent pas de résultats

**Solutions:**
1. Synchroniser les données:
   ```bash
   python manage.py sync_fuseki --action=upload
   ```

2. Vérifier le nombre de triplets:
   ```bash
   python manage.py sync_fuseki --action=info
   ```

---

## 📚 Ressources

- **Apache Jena Fuseki:** https://jena.apache.org/documentation/fuseki2/
- **SPARQL 1.1:** https://www.w3.org/TR/sparql11-query/
- **RDFLib:** https://rdflib.readthedocs.io/

---

## ✨ Fonctionnalités Disponibles

### ✅ Fonctionnel
- [x] Connexion à Fuseki
- [x] Requêtes SPARQL SELECT
- [x] Upload/Download de graphes RDF
- [x] Interface web de gestion
- [x] Commande Django sync_fuseki
- [x] Interface SPARQL opérationnelle
- [x] Requêtes prédéfinies
- [x] Calcul automatique des scores de bien-être
- [x] Graphiques d'évolution des scores

### 🎯 Points Importants
- **Aucun code existant n'a été modifié** (seulement ajouts)
- Interface SPARQL existante fonctionne maintenant
- Données RDF sont synchronisées entre Django et Fuseki
- Support complet de SPARQL 1.1

---

## 🎉 Résumé

Votre application est maintenant **complètement intégrée** avec Fuseki:

1. ✅ **Interface SPARQL** (`/ontologie/sparql/`) - Fonctionnelle
2. ✅ **Gestion Fuseki** (`/ontologie/fuseki/`) - Nouvelle interface
3. ✅ **Commandes Django** - `python manage.py sync_fuseki`
4. ✅ **Connecteur Python** - Utilisable dans votre code
5. ✅ **Scores de bien-être** - Calcul automatique
6. ✅ **Graphiques d'évolution** - Dashboard utilisateur

**L'application est prête pour la production!** 🚀
