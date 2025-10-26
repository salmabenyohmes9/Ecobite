#!/usr/bin/env python
"""
REPLACE THIS FILE WITH YOUR PROTÉGÉ RDF FILE
"""

import os
import shutil

def replace_rdf_file():
    """Replace the current RDF file with your Protégé file"""

    # CURRENT FILE TO REPLACE (Django loads this one)
    CURRENT_RDF_FILE = 'c:/Users/maram/django/ecobite/ontologie/ontology.rdf'

    # YOUR PROTÉGÉ FILE (update this path!)
    YOUR_PROTEGE_FILE = 'C:/Users/maram/Downloads/votre_ontologie.rdf'

    print("=== REMPLACEMENT DU FICHIER RDF ===")
    print(f"Fichier actuel: {CURRENT_RDF_FILE}")
    print(f"Votre fichier Protégé: {YOUR_PROTEGE_FILE}")

    if not os.path.exists(YOUR_PROTEGE_FILE):
        print("❌ Fichier Protégé introuvable!")
        print("Mettez à jour le chemin YOUR_PROTEGE_FILE ci-dessus")
        print("Votre fichier doit être au format RDF/XML (.rdf)")
        return False

    try:
        # Backup current file
        backup_file = CURRENT_RDF_FILE + '.backup'
        if os.path.exists(CURRENT_RDF_FILE):
            shutil.copy2(CURRENT_RDF_FILE, backup_file)
            print(f"✅ Sauvegarde créée: {backup_file}")

        # Replace with your file
        shutil.copy2(YOUR_PROTEGE_FILE, CURRENT_RDF_FILE)
        print(f"✅ Fichier remplacé avec succès!")

        # Show new file info
        new_size = os.path.getsize(CURRENT_RDF_FILE)
        print(f"📊 Nouveau fichier: {new_size / 1024:.1f} KB")

        # Test the file format
        with open(CURRENT_RDF_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
            if '<rdf:RDF' in content:
                print("✅ Format RDF/XML valide détecté")
            else:
                print("⚠️ Format non standard détecté")

        print("
🔄 PROCHAINES ÉTAPES:"        print("1. Redémarrer Django: python manage.py runserver")
        print("2. Tester: http://127.0.0.1:8000/ontologie/")
        print("3. Vérifier: python test_current_setup.py")

        return True

    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    print("🚀 REMPLACEZ CE FICHIER PAR VOTRE FICHIER PROTÉGÉ")
    print("=" * 60)

    # Ask for user's file path
    protege_path = input("Chemin vers votre fichier RDF de Protégé: ").strip()

    if protege_path and os.path.exists(protege_path):
        # Update the script with user's path
        with open(__file__, 'r') as f:
            content = f.read()

        content = content.replace("YOUR_PROTEGE_FILE = 'C:/Users/maram/Downloads/votre_ontologie.rdf'",
                                f"YOUR_PROTEGE_FILE = r'{protege_path}'")

        with open(__file__, 'w') as f:
            f.write(content)

        print(f"✅ Chemin mis à jour: {protege_path}")

        if replace_rdf_file():
            print("
🎉 SUCCÈS! Votre fichier RDF est intégré!"            print("Redémarrez Django et testez!")
        else:
            print("
❌ Échec du remplacement"    else:
        print("Aucun chemin fourni. Veuillez relancer avec le chemin de votre fichier.")
