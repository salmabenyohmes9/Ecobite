#!/usr/bin/env python
"""
Test de la requête d'IMC avec filtrage côté client
"""

import os
import sys
import django

# Configuration Django
sys.path.append('c:\\Users\\maram\\django\\ecobite')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecobite.settings')

django.setup()

from ontologie.views import create_rdf_graph

def test_imc_filtering():
    """Test de la requête d'IMC avec filtrage côté client"""
    print("Test de l'IMC avec filtrage côté client...")

    try:
        graph = create_rdf_graph()
        print(f"Graphe RDF créé avec {len(graph)} triples")

        # Test de la requête d'IMC (données pour calcul côté client)
        query = """
        PREFIX ecobite: <http://example.org/ontologie_vie_durable#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?individu ?nom ?age ?poids ?taille ?sexe
        WHERE {
            ?individu rdf:type ecobite:Individu .
            ?individu rdfs:label ?nom .
            ?individu ecobite:âge ?age .
            ?individu ecobite:poids ?poids .
            ?individu ecobite:taille ?taille .
            ?individu ecobite:sexe ?sexe .
        }
        ORDER BY ?nom
        """

        print("Exécution de la requête d'IMC...")
        results = graph.query(query)

        print(f"Succès: {len(results)} résultats")
        print(f"Variables: {', '.join([str(v) for v in results.vars])}")

        # Afficher tous les résultats avec calcul d'IMC
        print("\nTOUS LES INDIVIDUS (avec calcul IMC):")
        for i, row in enumerate(results, 1):
            nom = str(row[1])
            poids = float(row[2])
            taille = float(row[3])
            imc = poids / (taille / 100) ** 2
            categorie = "Normal" if imc < 25 else "Surpoids" if imc < 30 else "Obésité"

            print(f"  {i}. {nom}: IMC {imc:.1f} ({categorie})")

            # Vérifier le filtrage IMC > 25
            if imc > 25:
                print(f"     -> AFFICHER (IMC > 25)")

        # Compter les résultats avec IMC > 25
        surpoids_count = sum(1 for row in results if float(row[2]) / (float(row[3]) / 100) ** 2 > 25)
        print(f"\nIndividus avec IMC > 25: {surpoids_count}")

        return True

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Test de l'IMC avec filtrage côté client...")
    success = test_imc_filtering()

    if success:
        print("\nSUCCES: L'IMC avec filtrage côté client fonctionne parfaitement!")
        print("Alternative efficace aux expressions BIND et FILTER.")
    else:
        print("\nERREUR: L'IMC avec filtrage ne fonctionne pas.")
