#!/usr/bin/env python3
"""
Vérifier les recommandations réelles vs suggérées
"""
import os
import sys
import django

# Setup Django
sys.path.append('c:/Users/maram/django/Ecobite2')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')
django.setup()

from ontologie.models import rdf_graph
from RecommandationScore.models import RecommandationHybride

def verifier_recommandations_django():
    """Vérifier les recommandations dans Django"""
    print("=== RECOMMANDATIONS DANS DJANGO (Base de données) ===")
    
    recommandations = RecommandationHybride.objects.all()
    print(f"Nombre total de recommandations Django: {recommandations.count()}")
    
    for i, reco in enumerate(recommandations, 1):
        print(f"  {i}. ID: {reco.id}")
        print(f"     Recommande pour: {reco.individu}")
        print(f"     Priorite: {reco.priorite}")
        print(f"     Date creation: {reco.date_recommandation}")
        print(f"     Plan exercice: {reco.plan_exercice.nom if reco.plan_exercice else 'N/A'}")
        print(f"     Plan nutritionnel: {reco.plan_nutritionnel.nom if reco.plan_nutritionnel else 'N/A'}")
        print()

def verifier_recommandations_rdf():
    """Vérifier les recommandations dans RDF"""
    print("=== RECOMMANDATIONS DANS RDF (Graphe sémantique) ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?recommandation ?individuNom ?priorité ?statut
    WHERE {
        ?recommandation rdf:type ecobite:RecommandationHybride .
        ?recommandation ecobite:recommandéPour ?individu .
        ?individu rdfs:label ?individuNom .
        ?recommandation ecobite:priorité ?priorité .
        OPTIONAL { ?recommandation ecobite:statut ?statut . }
    }
    ORDER BY DESC(?priorité)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Nombre total de recommandations RDF: {len(results)}")
    
    for i, row in enumerate(results, 1):
        individuNom = row[1] if row[1] else "N/A"
        priorité = row[2] if row[2] else "N/A"
        statut = row[3] if row[3] else "En attente"
        
        print(f"  {i}. Utilisateur: {individuNom}")
        print(f"     Priorité: {priorité}, Statut: {statut}")

def verifier_suggestions_sparql():
    """Vérifier les suggestions SPARQL (ce qui POURRAIT être créé)"""
    print("=== SUGGESTIONS SPARQL (Analyse intelligente) ===")
    
    query = """
    PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?individu ?nom ?imc ?recommandationSuggérée
    WHERE {
        ?individu rdf:type ?type .
        ?type rdfs:subClassOf* ecobite:Individu .
        ?individu rdfs:label ?nom .
        ?individu ecobite:poids ?poids .
        ?individu ecobite:taille ?taille .
        
        # Calcul IMC
        BIND((?poids / ((?taille/100) * (?taille/100))) AS ?imc)
        
        # Logique de recommandation
        BIND(
            IF(?imc < 18.5, "Régime Équilibré + Exercice Modéré",
            IF(?imc < 25, "Maintien + Exercice Régulier", 
            IF(?imc < 30, "Régime Hyperprotéiné + Exercice Intense",
            "Plan Durabilité + Exercice Adapté"))) AS ?recommandationSuggérée
        )
        
        # Filtrer ceux SANS recommandation existante
        FILTER NOT EXISTS {
            ?recoExistante rdf:type ecobite:RecommandationHybride .
            ?recoExistante ecobite:recommandéPour ?individu .
        }
    }
    ORDER BY DESC(?imc)
    """
    
    results = list(rdf_graph.query(query))
    print(f"Nombre de suggestions (utilisateurs SANS recommandation): {len(results)}")
    
    for i, row in enumerate(results[:5], 1):  # Limiter à 5
        nom = row[1] if row[1] else "N/A"
        imc = f"{float(row[2]):.1f}" if row[2] else "N/A"
        suggestion = row[3] if row[3] else "N/A"
        
        print(f"  {i}. {nom} (IMC: {imc})")
        print(f"     SUGGESTION: {suggestion}")
        print(f"     STATUS: Pas encore créé dans Django")

if __name__ == '__main__':
    verifier_recommandations_django()
    print("\n" + "="*60 + "\n")
    verifier_recommandations_rdf()
    print("\n" + "="*60 + "\n")
    verifier_suggestions_sparql()
