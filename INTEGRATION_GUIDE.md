# EcoBites - Guide d'intégration RDF pour validation

## 🎯 OBJECTIF: Intégrer votre fichier RDF Protégé dans Django

Votre projet EcoBites utilise déjà une ontologie RDF! Voici comment utiliser votre fichier Protégé:

---

## 📋 ÉTAPE 1: Vérifier votre configuration actuelle

**Votre serveur Django fonctionne déjà:**
```bash
cd c:\Users\maram\django\ecobite
python manage.py runserver
```

**Testez les endpoints:**
- http://127.0.0.1:8000/ontologie/ ✅ Interface principale
- http://127.0.0.1:8000/ontologie/sparql/endpoint/ ✅ SPARQL API
- http://127.0.0.1:8000/ontologie/api/classes/ ✅ Classes API

---

## 🚀 OPTION 1: REMPLACEMENT RAPIDE (2 minutes) ⭐ RECOMMANDÉ

**Si vous avez votre fichier RDF de Protégé:**

1. **Trouvez votre fichier RDF:**
   - Format: `.rdf` (RDF/XML) ou `.ttl` (Turtle)
   - Exporté depuis Protégé

2. **Remplacez le fichier actuel:**
   ```bash
   # Copiez votre fichier Protégé vers:
   cp /chemin/vers/votre/fichier.rdf c:\Users\maram\django\ecobite\ontologie\ontology.rdf

   # Ou utilisez le script automatique:
   python quick_protege_setup.py
   ```

3. **Redémarrez Django:**
   ```bash
   python manage.py runserver
   ```

4. **Testez:**
   ```bash
   curl "http://127.0.0.1:8000/ontologie/sparql/endpoint/?query=SELECT%20%3Fs%20%3Fp%20%3Fo%20WHERE%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D%20LIMIT%205&format=json"
   ```

---

## 🔧 OPTION 2: SERVEUR FUSEKI (Plus avancé)

**Pour une meilleure performance:**

1. **Téléchargez Fuseki:**
   ```bash
   # Allez sur: https://jena.apache.org/download/
   # Téléchargez Apache Jena Fuseki
   # Extrayez le ZIP
   ```

2. **Démarrez Fuseki:**
   ```bash
   cd fuseki-server
   java -jar fuseki-server.jar
   # Accès: http://localhost:3030
   ```

3. **Créez un dataset avec votre RDF:**
   - Interface web: http://localhost:3030
   - Upload votre fichier .rdf
   - Notez le nom du dataset

4. **Modifiez Django pour utiliser Fuseki:**
   ```python
   # Dans ontologie/views.py, remplacez:
   results = list(rdf_graph.query(query))

   # Par:
   from SPARQLWrapper import SPARQLWrapper, JSON

   sparql = SPARQLWrapper("http://localhost:3030/votre-dataset/query")
   sparql.setQuery(query)
   sparql.setReturnFormat(JSON)
   results = sparql.query().convert()
   ```

---

## 📊 EXEMPLES DE REQUÊTES SPARQL

**Pour votre validation, testez ces requêtes:**

```bash
# 1. Compter les classes
curl "http://127.0.0.1:8000/ontologie/sparql/endpoint/?query=PREFIX%20owl%3A%20%3Chttp%3A%2F%2Fwww.w3.org%2F2002%2F07%2Fowl%23%3E%20SELECT%20%28COUNT%28%3Fclass%29%20AS%20%3Fcount%29%20WHERE%20%7B%20%3Fclass%20rdf%3Atype%20owl%3AClass%20%7D&format=json"

# 2. Lister les individus
curl "http://127.0.0.1:8000/ontologie/sparql/endpoint/?query=PREFIX%20ecobite%3A%20%3Chttp%3A%2F%2Fexample.org%2Fontologie_vie_durable%23%3E%20SELECT%20%3Findividu%20%3Fnom%20WHERE%20%7B%20%3Findividu%20rdf%3Atype%20ecobite%3AIndividu%20.%20%3Findividu%20rdfs%3Alabel%20%3Fnom%20%7D&format=json"

# 3. Données nutritionnelles
curl "http://127.0.0.1:8000/ontologie/sparql/endpoint/?query=PREFIX%20ecobite%3A%20%3Chttp%3A%2F%2Fexample.org%2Fontologie_vie_durable%23%3E%20SELECT%20%3Faliment%20%3Fnom%20%3Fcalories%20WHERE%20%7B%20%3Faliment%20rdf%3Atype%20ecobite%3AAliment%20.%20%3Faliment%20rdfs%3Alabel%20%3Fnom%20.%20%3Faliment%20ecobite%3AcaloriesAliment%20%3Fcalories%20%7D&format=json"
```

---

## ✅ VALIDATION CHECKLIST

**Pour votre validation dans 2 jours:**

1. **✅ Serveur Django fonctionnel**
2. **✅ Endpoints SPARQL opérationnels**
3. **✅ Votre fichier RDF Protégé intégré**
4. **✅ Requêtes SPARQL fonctionnelles**
5. **✅ Interface web accessible**

---

## 🎯 RÉSUMÉ RAPIDE

**Vous avez déjà 80% du travail fait!**

1. **Remplacez le fichier RDF:** `ontologie/ontology.rdf` ← votre fichier Protégé
2. **Redémarrez Django:** `python manage.py runserver`
3. **Testez:** Les endpoints SPARQL fonctionnent déjà
4. **Présentez:** Interface web + requêtes SPARQL

**Temps estimé: 5-10 minutes**

Pour Fuseki (optionnel): C'est plus pour la production, pas nécessaire pour la validation.

---

## 🆘 SUPPORT TECHNIQUE

Si problème:
1. Vérifiez votre fichier RDF s'ouvre dans Protégé
2. Assurez-vous format RDF/XML (.rdf)
3. Testez: `python manage.py runserver`
4. Vérifiez: http://127.0.0.1:8000/ontologie/

**Vous êtes prêts pour la validation!** 🚀
