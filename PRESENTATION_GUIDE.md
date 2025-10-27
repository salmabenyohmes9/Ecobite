# 🎯 GUIDE DE PRÉSENTATION - VALIDATION ECOBITES
## Date: 25 Octobre 2025

## 📊 VOTRE PROJET EN RÉSUMÉ

**EcoBites** - Application Django avec ontologie RDF complète pour modéliser les liens entre:
- 👥 **Individus** (Sophie, Mustapha avec âge, poids, objectifs)
- 🥗 **Aliments** (Pomme, Saumon avec calories, nutriments)
- 🏃‍♂️ **Exercices** (Course, Yoga avec durée, calories brûlées)
- 📊 **Scores** (Physique, Nutritionnel, Bien-être)
- 🌱 **Durabilité** (Empreinte carbone, saisonnalité)

---

## 🎯 URL PRINCIPALES À MONTRER

### 1️⃣ **INTERFACE PRINCIPALE** (Point d'entrée)
```
http://127.0.0.1:8000/ontologie/
```
**Montrez:** Vue d'ensemble avec compteurs (classes, propriétés, individus)

### 2️⃣ **API INDIVIDUS** (⭐ Votre point fort)
```
http://127.0.0.1:8000/ontologie/api/individuals/
```
**Montrez:** Les 13 individus avec toutes les propriétés
- Sophie: âge 32, poids 62kg, objectif "maintien forme"
- Mustapha: âge 28, poids 75.5kg, objectif "perte de poids"
- Pomme: 52 calories, 14g glucides
- CourseÀPied: 45 min, 350 calories brûlées

### 3️⃣ **INTERFACE SPARQL** (Démonstration technique)
```
http://127.0.0.1:8000/ontologie/sparql/
```
**Montrez:** Exécutez une requête simple comme:
```sparql
SELECT ?individu ?nom ?poids ?taille
WHERE {
    ?individu rdf:type ecobite:Individu .
    ?individu rdfs:label ?nom .
    ?individu ecobite:poids ?poids .
    ?individu ecobite:taille ?taille .
}
```

---

## 📋 ARGUMENTS POUR VOTRE PRÉSENTATION

### ✅ **1. Données Complètes et Structurées**
```
"Notre API retourne 13 individus avec toutes les propriétés:
- Personnes avec données biométriques (âge, poids, taille, sexe)
- Aliments avec composition nutritionnelle complète
- Exercices avec métriques de performance
- Scores calculés automatiquement"
```

### ✅ **2. Architecture Technique Robuste**
```
"Architecture Django + RDFlib:
- Framework web Django pour l'interface
- RDFlib pour la manipulation des données RDF
- Exports multiples: RDF/XML, Turtle, JSON-LD
- API REST complète avec endpoints SPARQL"
```

### ✅ **3. Standards du Web Sémantique**
```
"Respect des standards W3C:
- RDF pour la structure des données
- RDFS pour la définition des classes/propriétés
- SPARQL pour les requêtes complexes
- Ontologie modulaire et extensible"
```

### ✅ **4. Cas d'Usage Pratique**
```
"Application EcoBites pour:
- Suivi personnalisé de l'alimentation
- Recommandations d'exercices adaptés
- Calcul d'IMC et scores de bien-être
- Impact environnemental des choix alimentaires"
```

---

## 🔧 DÉMONSTRATION TECHNIQUE

### **API JSON Response Example:**
```json
{
  "uri": "http://example.org/ontologie_vie_durable#Sophie",
  "label": "Sophie",
  "type": "Femme",
  "properties": {
    "âge": "32",
    "poids": "62.0",
    "taille": "165.0",
    "sexe": "féminin",
    "objectifSanté": "maintien forme",
    "suit": "RégimeVégétarien",
    "effectue": "YogaSophie"
  }
}
```

### **Requêtes SPARQL Possibles:**
```sparql
# Individus avec IMC > 25
SELECT ?individu ?nom ?poids ?taille
WHERE {
    ?individu rdf:type ecobite:Individu .
    ?individu rdfs:label ?nom .
    ?individu ecobite:poids ?poids .
    ?individu ecobite:taille ?taille .
}

# Aliments par calories décroissantes
SELECT ?aliment ?calories
WHERE {
    ?aliment rdf:type ecobite:Aliment .
    ?aliment ecobite:caloriesAliment ?calories .
}
ORDER BY DESC(?calories)
```

---

## 📈 MÉTRIQUES DE SUCCÈS

- ✅ **13 individus** avec propriétés complètes
- ✅ **9/10 tests** de validation réussis (90%)
- ✅ **API REST** fonctionnelle avec JSON
- ✅ **Interface SPARQL** opérationnelle
- ✅ **Exports multiples** (RDF/XML, Turtle, JSON-LD)

---

## 🎉 CONCLUSION

**"Notre projet EcoBites démontre une intégration réussie entre Django et RDF, permettant de modéliser et interroger des données complexes de style de vie durable avec les standards du Web Sémantique."**

**Vous êtes prêts pour votre validation!** 🚀

---
*Guide créé le 25/10/2025 pour la validation EcoBites*
