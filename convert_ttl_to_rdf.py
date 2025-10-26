#!/usr/bin/env python
"""
CONVERTIR VOTRE FICHIER TTL PROTÉGÉ EN RDF
"""

from rdflib import Graph
import os

def convert_ttl_to_rdf():
    """Convert your Protégé TTL file to RDF format"""

    # VOTRE FICHIER TTL DE PROTÉGÉ (mettez à jour ce chemin)
    YOUR_TTL_FILE = 'c:/Users/maram/django/ecobite/ontologie_vie_durable.ttl'

    # FICHIER DE DESTINATION (que Django utilise)
    OUTPUT_RDF_FILE = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'

    print("=== CONVERSION TTL -> RDF ===")
    print(f"Fichier TTL source: {YOUR_TTL_FILE}")
    print(f"Fichier RDF destination: {OUTPUT_RDF_FILE}")

    if not os.path.exists(YOUR_TTL_FILE):
        print("❌ Fichier TTL de Protégé introuvable!")
        print("Vérifiez que ontologie_vie_durable.ttl existe")
        return False

    try:
        # Load TTL file
        graph = Graph()
        graph.parse(YOUR_TTL_FILE, format='turtle')

        print(f"✅ Chargé {len(graph)} triplets depuis votre fichier TTL")

        # Save as RDF
        graph.serialize(destination=OUTPUT_RDF_FILE, format='xml')

        print(f"✅ Convertit et sauvegardé en RDF/XML")

        # Show sample content
        print("\n📋 Échantillon de votre ontologie:")
        count = 0
        for s, p, o in graph:
            if count < 3:
                print(f"  {str(s).split('#')[-1]} --{str(p).split('#')[-1]}--> {str(o)}")
                count += 1

        print("
🔄 PROCHAINES ÉTAPES:"        print("1. Redémarrer Django: python manage.py runserver")
        print("2. Tester: http://127.0.0.1:8000/ontologie/")
        print("3. Vérifier: Votre ontologie Protégé est maintenant active!")

        return True

    except Exception as e:
        print(f"❌ Erreur de conversion: {e}")
        return False

if __name__ == "__main__":
    print("🚀 CONVERSION DE VOTRE ONTOLOGIE PROTÉGÉ")
    print("=" * 50)

    # Check if TTL file exists
    ttl_file = 'c:/Users/maram/django/ecobite/ontologie_vie_durable.ttl'
    if os.path.exists(ttl_file):
        print(f"✅ Fichier TTL trouvé: {ttl_file}")
        print("Conversion en cours...")

        if convert_ttl_to_rdf():
            print("
🎉 CONVERSION RÉUSSIE!"            print("Votre ontologie Protégé est maintenant intégrée!")
    else:
        print("❌ Fichier TTL non trouvé")
        print("Cherchez votre fichier exporté de Protégé (.ttl ou .rdf)")

        # Ask for user's file
        user_file = input("Chemin vers votre fichier Protégé: ").strip()
        if user_file and os.path.exists(user_file):
            print(f"Conversion de {user_file}...")

            # Update script with user's path
            with open(__file__, 'r') as f:
                content = f.read()

            content = content.replace("YOUR_TTL_FILE = 'c:/Users/maram/django/ecobite/ontologie_vie_durable.ttl'",
                                    f"YOUR_TTL_FILE = r'{user_file}'")

            with open(__file__, 'w') as f:
                f.write(content)

            convert_ttl_to_rdf()
