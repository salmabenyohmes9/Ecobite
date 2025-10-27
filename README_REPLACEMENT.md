# GUIDE FINAL - REMPLACEMENT RDF POUR VALIDATION

## 🎯 RÉPONSE DIRECTE À VOTRE QUESTION

**Le fichier à remplacer est:**
```
c:\Users\maram\django\ecobite\ontologie\ontology.rdf
```

---

## 🚀 SOLUTION LA PLUS RAPIDE (2 minutes)

### ✅ SI VOUS AVEZ UN FICHIER .RDF DE PROTÉGÉ:
```bash
# 1. Copiez votre fichier
cp /votre/chemin/votre_fichier.rdf c:\Users\maram\django\ecobite\ontologie\ontology.rdf

# 2. Redémarrez Django
cd c:\Users\maram\django\ecobite
python manage.py runserver
```

### ✅ SI VOUS AVEZ UN FICHIER .TTL DE PROTÉGÉ:
```bash
# 1. Conversion automatique (déjà faite!)
python simple_convert.py

# 2. Redémarrez Django
python manage.py runserver
```

---

## 📊 VÉRIFICATION

**Testez que ça fonctionne:**
```bash
# Test 1: Serveur
curl http://127.0.0.1:8000/ontologie/

# Test 2: SPARQL
curl "http://127.0.0.1:8000/ontologie/sparql/endpoint/?query=SELECT%20%3Fs%20%3Fp%20%3Fo%20WHERE%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D%20LIMIT%205&format=json"
```

---

## 🎉 RÉSULTAT FINAL

**Après remplacement:**
- ✅ Votre ontologie Protégé est active
- ✅ SPARQL fonctionne avec vos données
- ✅ Interface web affiche vos classes/propriétés
- ✅ APIs retournent vos individus

---

## 📋 FICHIERS DANS VOTRE PROJET

**Fichiers RDF actuels:**
- `ontologie/ontology.rdf` ← **CECI EST LE FICHIER À REMPLACER**
- `ecobites_data.rdf` ← Ancien fichier (ignoré)
- `ontologie_vie_durable.ttl` ← Votre fichier Turtle original

**Django utilise:** `ontologie/ontology.rdf`

---

## 🏆 PRÊT POUR VALIDATION!

**URLs à montrer:**
- Interface: http://127.0.0.1:8000/ontologie/
- SPARQL: http://127.0.0.1:8000/ontologie/sparql/
- API: http://127.0.0.1:8000/ontologie/api/classes/

**Votre ontologie EcoBites est maintenant intégrée!** 🚀
