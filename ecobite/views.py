from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from django.db.models import Avg, Count
from userprofil.models import Individu
from ActivityExercice.models import ActiviteExercice
from AlimentationNutrition.models import Aliment
from RecommandationScore.models import RecommandationHybride, ScoreBienEtre
from durabiliteImparctEnvironnement.models import EmpreinteCarbone
from django.db.models import Avg, Count, Sum, Max, Min

@require_http_methods(["GET", "POST"])
@login_required
def custom_logout(request):
    """Vue de déconnexion qui accepte GET et POST"""
    if request.method == 'POST':
        logout(request)
        return redirect('/')
    else:
        # Pour les requêtes GET, afficher une page de confirmation
        return render(request, 'registration/logout_confirm.html')

@login_required
def rdf_export(request):
    """Export principal des données en RDF/XML"""
    rdf_content = generate_rdf_xml()

    # Générer un aperçu (premières 50 lignes)
    rdf_lines = rdf_content.split('\n')
    rdf_preview = '\n'.join(rdf_lines[:50]) + '\n...'

    # Statistiques pour le template
    stats = {
        'individus_count': Individu.objects.count(),
        'aliments_count': Aliment.objects.count(),
        'activites_count': ActiviteExercice.objects.count(),
        'scores_count': ScoreBienEtre.objects.count(),
        'empreintes_count': EmpreinteCarbone.objects.count(),
        'rdf_preview': rdf_preview,
    }

    context = {
        **stats,
        'rdf_content': rdf_content,
    }

    return render(request, 'rdf_export.html', context)

@login_required
def rdf_download(request):
    """Téléchargement direct du RDF/XML"""
    rdf_content = generate_rdf_xml()
    response = HttpResponse(rdf_content, content_type='application/rdf+xml')
    response['Content-Disposition'] = 'attachment; filename="ecobites_data.rdf"'
    return response

def generate_rdf_xml():
    """Génère le contenu RDF/XML à partir des données de l'application"""
    # En-tête RDF
    rdf = ['<?xml version="1.0" encoding="UTF-8"?>']
    rdf.append('<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"')
    rdf.append('         xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"')
    rdf.append('         xmlns:owl="http://www.w3.org/2002/07/owl#"')
    rdf.append('         xmlns:ecobite="http://example.org/ontologie_vie_durable#">')

    # Ajouter l'ontologie
    rdf.append('  <owl:Ontology rdf:about="http://example.org/ontologie_vie_durable">')
    rdf.append('    <rdfs:comment>Ontologie modélisant les liens entre l\'alimentation, les habitudes de vie, l\'activité physique et la durabilité environnementale</rdfs:comment>')
    rdf.append('    <rdfs:label>Ontologie Vie Durable</rdfs:label>')
    rdf.append('  </owl:Ontology>')

    # Ajouter les individus
    for individu in Individu.objects.all():
        rdf.append(f'  <Individu rdf:about="http://example.org/individu#{individu.id}">')
        rdf.append(f'    <rdfs:label>{individu.nom}</rdfs:label>')
        rdf.append(f'    <age rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">{individu.age}</age>')
        rdf.append(f'    <poids rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{individu.poids}</poids>')
        rdf.append(f'    <taille rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{individu.taille}</taille>')
        rdf.append(f'    <sexe>{individu.sexe}</sexe>')
        if individu.objectif_sante:
            rdf.append(f'    <objectifSante>{individu.objectif_sante}</objectifSante>')
        if individu.niveau_physique:
            rdf.append(f'    <niveauPhysique>{individu.niveau_physique.niveau}</niveauPhysique>')
        rdf.append('  </Individu>')

    # Ajouter les aliments
    for aliment in Aliment.objects.all():
        rdf.append(f'  <Aliment rdf:about="http://example.org/aliment#{aliment.id}">')
        rdf.append(f'    <rdfs:label>{aliment.nom}</rdfs:label>')
        rdf.append(f'    <categorie>{aliment.categorie}</categorie>')
        rdf.append(f'    <caloriesAliment rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{aliment.calories_aliment}</caloriesAliment>')
        rdf.append(f'    <proteines rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{aliment.proteines}</proteines>')
        rdf.append(f'    <glucides rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{aliment.glucides}</glucides>')
        rdf.append(f'    <lipides rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{aliment.lipides}</lipides>')
        rdf.append('  </Aliment>')

    # Ajouter les activités
    for activite in ActiviteExercice.objects.select_related('individu', 'type_exercice').all():
        rdf.append(f'  <ActiviteExercice rdf:about="http://example.org/activite#{activite.id}">')
        rdf.append(f'    <rdfs:label>Activité de {activite.individu.nom}</rdfs:label>')
        rdf.append(f'    <dureeExercice rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">{activite.duree_exercice}</dureeExercice>')
        rdf.append(f'    <intensiteExercice>{activite.intensite_exercice}</intensiteExercice>')
        rdf.append(f'    <caloriesBrulees rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{activite.calories_brulées}</caloriesBrulees>')
        rdf.append(f'    <effectue rdf:resource="http://example.org/individu#{activite.individu.id}"/>')
        rdf.append('  </ActiviteExercice>')

    # Ajouter les scores de bien-être
    for score in ScoreBienEtre.objects.select_related('individu').all():
        rdf.append(f'  <ScoreBienEtre rdf:about="http://example.org/score#{score.id}">')
        rdf.append(f'    <rdfs:label>Score de {score.individu.nom}</rdfs:label>')
        rdf.append(f'    <scorePhysique rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{score.score_physique}</scorePhysique>')
        rdf.append(f'    <scoreNutritionnel rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{score.score_nutritionnel}</scoreNutritionnel>')
        rdf.append(f'    <individu rdf:resource="http://example.org/individu#{score.individu.id}"/>')
        rdf.append('  </ScoreBienEtre>')

    # Ajouter les empreintes carbone
    for empreinte in EmpreinteCarbone.objects.select_related('aliment').all():
        rdf.append(f'  <EmpreinteCarbone rdf:about="http://example.org/empreinte#{empreinte.id}">')
        rdf.append(f'    <rdfs:label>Empreinte de {empreinte.aliment.nom}</rdfs:label>')
        rdf.append(f'    <valeur rdf:datatype="http://www.w3.org/2001/XMLSchema#float">{empreinte.valeur}</valeur>')
        rdf.append(f'    <aliment rdf:resource="http://example.org/aliment#{empreinte.aliment.id}"/>')
        rdf.append('  </EmpreinteCarbone>')

    rdf.append('</rdf:RDF>')
    return '\n'.join(rdf)

@login_required
def dashboard(request):
    try:
        # Statistiques avec gestion des valeurs nulles
        individus = Individu.objects.all()
        imc_values = [individu.imc for individu in individus if individu.imc > 0]

        stats = {
            'individus_count': Individu.objects.count(),
            'activites_count': ActiviteExercice.objects.count(),
            'aliments_count': Aliment.objects.count(),
            'recommandations_count': RecommandationHybride.objects.count(),
            'avg_score_physique': ScoreBienEtre.objects.aggregate(avg=Avg('score_physique'))['avg'] or 0,
            'avg_score_nutritionnel': ScoreBienEtre.objects.aggregate(avg=Avg('score_nutritionnel'))['avg'] or 0,
            'avg_calories_brulées': ActiviteExercice.objects.aggregate(avg=Avg('calories_brulées'))['avg'] or 0,
            'avg_empreinte_carbone': EmpreinteCarbone.objects.aggregate(avg=Avg('valeur'))['avg'] or 0,
            'avg_imc': sum(imc_values) / len(imc_values) if imc_values else 0,
            'avg_score_bien_etre_global': ScoreBienEtre.objects.aggregate(avg_total=(Avg('score_physique') + Avg('score_nutritionnel'))/2)['avg_total'] or 0,
        }
        
        # Activités récentes
        recent_activities = ActiviteExercice.objects.select_related('individu', 'type_exercice').order_by('-date')[:5]
        
        context = {
            'stats': stats,
            'recent_activities': recent_activities,
        }
        
    except Exception as e:
        # En cas d'erreur (tables non créées, etc.)
        context = {
            'stats': {
                'individus_count': 0,
                'activites_count': 0,
                'aliments_count': 0,
                'recommandations_count': 0,
                'avg_score_physique': 0,
                'avg_score_nutritionnel': 0,
                'avg_calories_brulées': 0,
                'avg_empreinte_carbone': 0,
                'avg_imc': 0,
                'avg_score_bien_etre_global': 0,
            },
            'recent_activities': [],
            'error': str(e)
        }
    
    return render(request, 'dashboard/index.html', context)