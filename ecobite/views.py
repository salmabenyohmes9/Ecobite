from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from django.db.models import Avg, Count
from django.contrib import messages
from django import forms
import json
from userprofil.models import Individu, RoutineQuotidienne
from ActivityExercice.models import ActiviteExercice
from AlimentationNutrition.models import Aliment, RegimeAlimentaire, Alimentation, EquilibreNutritif
from RecommandationScore.models import RecommandationHybride, ScoreBienEtre
from RecommandationScore.utils import calculer_et_sauvegarder_scores, obtenir_historique_scores
from durabiliteImparctEnvironnement.models import EmpreinteCarbone, DurabiliteLifestyle
from django.db.models import Avg, Count, Sum, Max, Min

class CustomUserCreationForm(UserCreationForm):
    """Formulaire d'inscription personnalisé avec first_name, last_name et email"""
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Votre prénom'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Votre nom'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'votre.email@exemple.com'
        })
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "password1", "password2")

def register(request):
    """Vue d'inscription des nouveaux utilisateurs"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Rediriger vers la page de login sans message pour éviter les problèmes de middleware
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})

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
    """Vue dashboard adaptative selon le profil utilisateur"""
    user = request.user

    # PRIORITÉ: Si l'utilisateur est staff/admin, afficher le dashboard admin PAR DÉFAUT
    # même s'il a un profil personnel
    if user.is_staff or user.is_superuser:
        return dashboard_admin(request)

    # Pour les utilisateurs non-staff, vérifier s'ils ont un profil
    try:
        individu = Individu.objects.get(user=user)
        has_profile = True
    except Individu.DoesNotExist:
        has_profile = False
        individu = None

    # Si l'utilisateur n'a pas de profil, afficher message
    if not has_profile:
        context = {
            'user_data': {'individu': None, 'message': 'Veuillez créer votre profil pour voir votre dashboard personnel.'},
            'activities_data': {'recent_activities': []},
            'nutrition_data': {},
            'sustainability_data': {},
            'user': user,
            'dashboard_type': 'user',
            'needs_profile': True,
            'show_sidebar': True,  # Sidebar visible même sans profil
        }
        return render(request, 'dashboard/user_dashboard.html', context)

    # Si l'utilisateur a un profil, afficher le dashboard personnel
    return dashboard_user(request, individu)


def dashboard_admin(request):
    """Vue dashboard admin pour les utilisateurs sans profil"""
    user = request.user

    try:
        # Statistiques de base
        stats = {
            'individus_count': Individu.objects.count(),
            'activites_count': ActiviteExercice.objects.count(),
            'aliments_count': Aliment.objects.count(),
            'recommandations_count': RecommandationHybride.objects.count(),
        }

        # Calcul des moyennes pour les statistiques de bien-être
        try:
            # Scores physiques et nutritionnels moyens
            scores_bien_etre = ScoreBienEtre.objects.all()
            if scores_bien_etre.exists():
                stats['avg_score_physique'] = scores_bien_etre.aggregate(Avg('score_physique'))['score_physique__avg'] or 0
                stats['avg_score_nutritionnel'] = scores_bien_etre.aggregate(Avg('score_nutritionnel'))['score_nutritionnel__avg'] or 0
                stats['avg_score_bien_etre_global'] = scores_bien_etre.aggregate(Avg('score_total'))['score_total__avg'] or 0
            else:
                stats['avg_score_physique'] = 0
                stats['avg_score_nutritionnel'] = 0
                stats['avg_score_bien_etre_global'] = 0
        except Exception:
            stats['avg_score_physique'] = 0
            stats['avg_score_nutritionnel'] = 0
            stats['avg_score_bien_etre_global'] = 0

        try:
            # IMC moyen
            individus = Individu.objects.all()
            if individus.exists():
                imc_values = [individu.imc for individu in individus if individu.imc > 0]
                stats['avg_imc'] = sum(imc_values) / len(imc_values) if imc_values else 0
            else:
                stats['avg_imc'] = 0
        except Exception:
            stats['avg_imc'] = 0

        try:
            # Empreinte carbone moyenne
            empreintes = EmpreinteCarbone.objects.all()
            if empreintes.exists():
                stats['avg_empreinte_carbone'] = empreintes.aggregate(Avg('valeur'))['valeur__avg'] or 0
            else:
                stats['avg_empreinte_carbone'] = 0
        except Exception:
            stats['avg_empreinte_carbone'] = 0

        # Activités récentes
        recent_activities = ActiviteExercice.objects.select_related('individu', 'type_exercice').order_by('-date')[:5]

        context = {
            'stats': stats,
            'recent_activities': recent_activities,
            'user': user,
            'dashboard_type': 'admin',
            'show_sidebar': True  # Sidebar visible sur le dashboard
        }

    except Exception as e:
        # Version d'urgence en cas d'erreur
        context = {
            'stats': {
                'individus_count': 0,
                'activites_count': 0,
                'aliments_count': 0,
                'recommandations_count': 0,
                'avg_score_physique': 0,
                'avg_score_nutritionnel': 0,
                'avg_imc': 0,
                'avg_score_bien_etre_global': 0,
                'avg_empreinte_carbone': 0,
            },
            'recent_activities': [],
            'user': user,
            'dashboard_type': 'admin',
            'show_sidebar': True,  # Sidebar visible même en cas d'erreur
            'error': str(e)
        }

    return render(request, 'dashboard/index.html', context)


@login_required
def my_dashboard(request):
    """Vue dashboard personnel pour staff qui veulent voir leur propre profil"""
    user = request.user
    
    try:
        individu = Individu.objects.get(user=user)
        return dashboard_user(request, individu)
    except Individu.DoesNotExist:
        messages.info(request, "Vous n'avez pas encore de profil personnel. Créez-le pour accéder à votre dashboard personnel.")
        return redirect('userprofil:ajouter_individu')


def dashboard_user(request, individu):
    """Vue dashboard personnel pour les utilisateurs avec profil"""
    user = request.user

    try:
        # CALCUL AUTOMATIQUE DES SCORES DE BIEN-ÊTRE
        # Calculer et sauvegarder les scores à chaque visite du dashboard
        score_bien_etre = calculer_et_sauvegarder_scores(individu)
        
        # Récupérer l'historique des scores pour les graphiques (30 derniers jours)
        historique_scores = obtenir_historique_scores(individu, jours=30)
        
        # Données personnelles de l'utilisateur
        user_data = {
            'individu': individu,
            'photo_url': None,  # Peut être ajouté plus tard si upload de photos
            'age': individu.age,
            'sexe': individu.get_sexe_display(),
            'poids': individu.poids,
            'taille': individu.taille,
            'imc': individu.imc,
            'categorie_imc': individu.categorie_imc,
            'objectif_sante': individu.objectif_sante,
            'niveau_physique': individu.niveau_physique.get_niveau_display() if individu.niveau_physique else 'Non défini',
            # Scores calculés automatiquement
            'score_physique': score_bien_etre.score_physique,
            'score_nutritionnel': score_bien_etre.score_nutritionnel,
            'score_bien_etre_global': score_bien_etre.score_total,
            # Historique pour les graphiques (converti en JSON pour JavaScript)
            'historique_scores': json.dumps(historique_scores),
        }

        # GESTION 2: EXERCICES & ACTIVITÉS
        activities_data = {}
        # Dernières activités (5 dernières)
        recent_activities = ActiviteExercice.objects.filter(individu=individu).select_related('type_exercice').order_by('-date')[:5]
        activities_data['recent_activities'] = recent_activities

        # Type d'exercice préféré (nom lisible) and inferred location (intérieur/extérieur)
        preferred_exercise = ActiviteExercice.objects.filter(individu=individu).values('type_exercice__nom', 'type_exercice__type_exercice').annotate(count=Count('id')).order_by('-count').first()
        if preferred_exercise:
            activities_data['preferred_exercise_type'] = preferred_exercise.get('type_exercice__nom') or preferred_exercise.get('type_exercice__type_exercice')
            # heuristic mapping to intérieur/extérieur when not explicitly available in model
            loc_map = {
                'cardio': 'extérieur',
                'musculation': 'intérieur',
                'yoga': 'intérieur',
                'sport_co': 'extérieur',
                'autre': 'intérieur'
            }
            code = preferred_exercise.get('type_exercice__type_exercice')
            activities_data['preferred_exercise_location'] = loc_map.get(code, 'Non spécifié')
        else:
            activities_data['preferred_exercise_type'] = 'Non défini'
            activities_data['preferred_exercise_location'] = 'Non spécifié'

        # Calories brûlées cette semaine
        from datetime import timedelta
        from django.utils import timezone
        week_ago = timezone.now() - timedelta(days=7)
        weekly_calories = ActiviteExercice.objects.filter(individu=individu, date__gte=week_ago).aggregate(Sum('calories_brulées'))['calories_brulées__sum'] or 0
        activities_data['weekly_calories'] = weekly_calories

        # Durée totale d'entraînement cette semaine (en minutes)
        weekly_duration = ActiviteExercice.objects.filter(individu=individu, date__gte=week_ago).aggregate(Sum('duree_exercice'))['duree_exercice__sum'] or 0
        activities_data['weekly_duration'] = weekly_duration

        # Prochain entraînement programmé (inféré depuis la routine de l'individu si disponible)
        try:
            routine = individu.routine_quotidienne
            if routine:
                now = timezone.now()
                # daily -> today at 18:00 or tomorrow
                if routine.frequence == 'quotidienne':
                    target_hour = 18
                    if now.hour < target_hour:
                        next_dt = now.replace(hour=target_hour, minute=0, second=0, microsecond=0)
                    else:
                        next_dt = (now + timedelta(days=1)).replace(hour=target_hour, minute=0, second=0, microsecond=0)
                    activities_data['next_workout'] = next_dt.strftime('%d/%m/%Y %H:%M')
                elif routine.frequence == 'hebdomadaire':
                    # schedule next in 7 days at 18:00 (heuristic)
                    next_dt = (timezone.now() + timedelta(days=7)).replace(hour=18, minute=0, second=0, microsecond=0)
                    activities_data['next_workout'] = next_dt.strftime('%d/%m/%Y %H:%M')
                else:
                    activities_data['next_workout'] = 'À planifier selon vos objectifs'
            else:
                activities_data['next_workout'] = 'Planifiez votre prochain entraînement'
        except Exception:
            activities_data['next_workout'] = 'Planifiez votre prochain entraînement'

        # Historique des performances (dernières 10 activités)
        performance_history = ActiviteExercice.objects.filter(individu=individu).order_by('-date')[:10]
        activities_data['performance_history'] = performance_history

        # GESTION 3: ALIMENTATION & ALIMENTS
        nutrition_data = {}
        try:
            # Récupérer l'alimentation active
            alimentation = individu.alimentation_set.first()
            if alimentation:
                nutrition_data['regime_type'] = alimentation.regime.get_type_regime_display()
                nutrition_data['apport_calorique'] = alimentation.equilibrenutritif_set.first().apport_energetique if alimentation.equilibrenutritif_set.exists() else 0

                # Aliments consommés récemment (via régime)
                recent_foods = alimentation.regime.aliments_recommandes.all()[:5]
                nutrition_data['recent_foods'] = recent_foods

                # Équilibre nutritionnel
                if alimentation.regime.aliments_recommandes.exists():
                    total_proteines = sum(food.proteines for food in alimentation.regime.aliments_recommandes.all())
                    total_glucides = sum(food.glucides for food in alimentation.regime.aliments_recommandes.all())
                    total_lipides = sum(food.lipides for food in alimentation.regime.aliments_recommandes.all())
                    total_aliments = alimentation.regime.aliments_recommandes.count()

                    if total_aliments > 0:
                        nutrition_data['avg_proteines'] = total_proteines / total_aliments
                        nutrition_data['avg_glucides'] = total_glucides / total_aliments
                        nutrition_data['avg_lipides'] = total_lipides / total_aliments

                # Recommandations d'aliments (aliments avec meilleur score nutritionnel)
                recommendations = Aliment.objects.order_by('-score_nutritionnel')[:5]
                nutrition_data['food_recommendations'] = recommendations

                # Alertes nutritionnelles (carences potentielles)
                carences = alimentation.get_carences_nutritionnelles()
                nutrition_data['nutrition_alerts'] = carences
            else:
                nutrition_data['regime_type'] = 'Non défini'
                nutrition_data['apport_calorique'] = 0
                nutrition_data['recent_foods'] = []
                nutrition_data['avg_proteines'] = 0
                nutrition_data['avg_glucides'] = 0
                nutrition_data['avg_lipides'] = 0
                nutrition_data['food_recommendations'] = []
                nutrition_data['nutrition_alerts'] = []
        except Exception:
            nutrition_data['regime_type'] = 'Non défini'
            nutrition_data['apport_calorique'] = 0
            nutrition_data['recent_foods'] = []
            nutrition_data['avg_proteines'] = 0
            nutrition_data['avg_glucides'] = 0
            nutrition_data['avg_lipides'] = 0
            nutrition_data['food_recommendations'] = []
            nutrition_data['nutrition_alerts'] = []

        # GESTION 4: DURABILITÉ & ROUTINES
        sustainability_data = {}
        try:
            # Empreinte carbone personnelle (moyenne des empreintes des aliments du régime)
            if 'recent_foods' in nutrition_data and nutrition_data['recent_foods']:
                empreintes = []
                for food in nutrition_data['recent_foods']:
                    try:
                        empreinte = EmpreinteCarbone.objects.get(aliment=food)
                        empreintes.append(empreinte.valeur)
                    except EmpreinteCarbone.DoesNotExist:
                        continue
                sustainability_data['personal_carbon_footprint'] = sum(empreintes) / len(empreintes) if empreintes else 0
            else:
                sustainability_data['personal_carbon_footprint'] = 0

            # Routines quotidiennes actives
            routines_actives = individu.routine_quotidienne
            sustainability_data['active_routines'] = routines_actives

            # Impact environnemental des habitudes (simplifié)
            sustainability_data['environmental_impact'] = 'Moyen' if sustainability_data['personal_carbon_footprint'] > 5 else 'Faible'

            # Objectifs de durabilité
            sustainability_data['sustainability_goals'] = 'Réduire l\'empreinte carbone de 20%'

            # Progrès vers un mode de vie écologique
            sustainability_data['eco_progress'] = min(100, 100 - (sustainability_data['personal_carbon_footprint'] * 10))

            # Suggestions d'amélioration
            sustainability_data['improvement_suggestions'] = [
                'Privilégier les aliments de saison',
                'Réduire la consommation de viande',
                'Utiliser des transports écologiques'
            ]

            # Détails de la routine utilisateur et métriques durabilité
            try:
                user_routine = individu.routine_quotidienne
            except Exception:
                user_routine = None

            if user_routine:
                # Basic routine info
                sustainability_data['user_routine_name'] = getattr(user_routine, 'nom', None)
                sustainability_data['user_routine_freq'] = getattr(user_routine, 'frequence', None)

                # Preferred durabilité from the user's routine (if linked)
                durab = getattr(user_routine, 'durabilite', None)
                if durab:
                    sustainability_data['preferred_durabilite_type'] = getattr(durab, 'get_type_durabilite_display', lambda: 'Non défini')()
                    sustainability_data['preferred_durabilite_name'] = getattr(durab, 'nom', None)
                else:
                    sustainability_data['preferred_durabilite_type'] = 'Non défini'
                    sustainability_data['preferred_durabilite_name'] = None

                # Estimate weekly minutes depending on frequency
                try:
                    if user_routine.frequence == 'quotidienne':
                        weekly_minutes = user_routine.duree * 7
                    elif user_routine.frequence == 'hebdomadaire':
                        weekly_minutes = user_routine.duree
                    elif user_routine.frequence == 'mensuelle':
                        # approximate monthly -> divide by 4 to get weekly average
                        weekly_minutes = user_routine.duree / 4.0
                    else:
                        weekly_minutes = user_routine.duree
                except Exception:
                    weekly_minutes = 0
                sustainability_data['weekly_routine_minutes'] = weekly_minutes

                # Next routine time (heuristic)
                try:
                    now = timezone.now()
                    if user_routine.frequence == 'quotidienne':
                        target_hour = 9
                        if now.hour < target_hour:
                            next_rt = now.replace(hour=target_hour, minute=0, second=0, microsecond=0)
                        else:
                            next_rt = (now + timedelta(days=1)).replace(hour=target_hour, minute=0, second=0, microsecond=0)
                        sustainability_data['next_routine'] = next_rt.strftime('%d/%m/%Y %H:%M')
                    elif user_routine.frequence == 'hebdomadaire':
                        next_rt = (timezone.now() + timedelta(days=7)).replace(hour=9, minute=0, second=0, microsecond=0)
                        sustainability_data['next_routine'] = next_rt.strftime('%d/%m/%Y %H:%M')
                    else:
                        sustainability_data['next_routine'] = 'À planifier'
                except Exception:
                    sustainability_data['next_routine'] = 'À planifier'

            else:
                sustainability_data['user_routine_name'] = None
                sustainability_data['user_routine_freq'] = None
                sustainability_data['preferred_durabilite_type'] = 'Non défini'
                sustainability_data['preferred_durabilite_name'] = None
                sustainability_data['weekly_routine_minutes'] = 0
                sustainability_data['next_routine'] = 'Aucune routine'

        except Exception:
            sustainability_data['personal_carbon_footprint'] = 0
            sustainability_data['active_routines'] = None
            sustainability_data['environmental_impact'] = 'Non calculé'
            sustainability_data['sustainability_goals'] = 'Définir des objectifs'
            sustainability_data['eco_progress'] = 0
            sustainability_data['improvement_suggestions'] = []

        context = {
            'user_data': user_data,
            'activities_data': activities_data,
            'nutrition_data': nutrition_data,
            'sustainability_data': sustainability_data,
            'user': user,
            'dashboard_type': 'user',
            'show_sidebar': True  # Sidebar visible sur le dashboard utilisateur
        }

    except Exception as e:
        # Version d'urgence en cas d'erreur
        context = {
            'user_data': {'individu': individu, 'error': 'Erreur lors du chargement des données'},
            'activities_data': {'recent_activities': [], 'error': str(e)},
            'nutrition_data': {'error': str(e)},
            'sustainability_data': {'error': str(e)},
            'user': user,
            'dashboard_type': 'user',
            'show_sidebar': True,  # Sidebar visible même en cas d'erreur
            'error': str(e)
        }

    return render(request, 'dashboard/user_dashboard.html', context)


@login_required
def ai_home(request):
    """Page d'accueil moderne avec intégration des APIs IA"""
    user = request.user
    
    # Vérifier si l'utilisateur a un profil
    try:
        individu = Individu.objects.get(user=user)
        has_profile = True
    except Individu.DoesNotExist:
        has_profile = False
        individu = None
    
    # Données de base pour l'IA
    ai_data = {
        'chat_available': True,
        'recommendations_available': True,
        'analysis_available': has_profile,
        'personalized_content': has_profile,
    }
    
    # Si l'utilisateur a un profil, calculer des données personnalisées
    if has_profile:
        # Calcul automatique des scores pour l'IA
        try:
            score_bien_etre = calculer_et_sauvegarder_scores(individu)
            # Calculer le score total manuellement
            user_total_score = (score_bien_etre.score_physique + score_bien_etre.score_nutritionnel) / 2
            ai_data.update({
                'user_score': user_total_score,
                'health_status': 'Excellent' if user_total_score > 80 else 'Bon' if user_total_score > 60 else 'À améliorer',
                'fitness_level': individu.niveau_physique.niveau if individu.niveau_physique else 'Non défini',
                'bmi': individu.imc,
                'bmi_category': individu.categorie_imc,
            })
        except Exception:
            ai_data.update({
                'user_score': 0,
                'health_status': 'Non calculé',
                'fitness_level': 'Non défini',
                'bmi': 0,
                'bmi_category': 'Non calculé',
            })
        
        # Données d'activité récentes pour l'IA
        recent_activities = ActiviteExercice.objects.filter(individu=individu).order_by('-date')[:5]
        ai_data['recent_activities_count'] = recent_activities.count()
        
        # Données nutritionnelles pour l'IA
        try:
            alimentation = individu.alimentation_set.first()
            if alimentation:
                ai_data['nutrition_plan'] = alimentation.regime.get_type_regime_display()
                ai_data['has_nutrition_plan'] = True
            else:
                ai_data['nutrition_plan'] = None
                ai_data['has_nutrition_plan'] = False
        except Exception:
            ai_data['nutrition_plan'] = None
            ai_data['has_nutrition_plan'] = False
    
    # Statistiques globales pour l'IA
    ai_data.update({
        'total_users': Individu.objects.count(),
        'total_activities': ActiviteExercice.objects.count(),
        'total_foods': Aliment.objects.count(),
        'avg_user_score': 0,  # Calculé séparément car score_total est une propriété
    })
    
    context = {
        'user': user,
        'individu': individu,
        'has_profile': has_profile,
        'ai_data': ai_data,
        'page_title': 'EcoBites AI - Votre Assistant Santé Intelligent',
        'show_sidebar': True  # Sidebar visible sur la page IA
    }
    
    return render(request, 'ai_home.html', context)


def public_home(request):
    """Page d'accueil publique pour présenter l'application"""
    # Statistiques pour la page d'accueil
    stats = {
        'users_count': Individu.objects.count(),
        'activities_count': ActiviteExercice.objects.count(),
        'foods_count': Aliment.objects.count(),
    }
    
    # Données IA contextuelles pour la démonstration
    ai_data = {
        'bmi': 22.5,  # IMC exemple
        'weekly_calories': 1200,  # Calories brûlées exemple
        'carbon_footprint': 2.1,  # Empreinte carbone exemple
        'wellness_score': 78,  # Score bien-être exemple
        'nutrition_tips': [
            "Privilégiez les aliments de saison",
            "Hydratez-vous régulièrement",
            "Équilibrez vos macronutriments"
        ],
        'fitness_tips': [
            "30 minutes d'activité par jour",
            "Variez vos exercices",
            "Écoutez votre corps"
        ],
        'eco_tips': [
            "Choisissez des produits locaux",
            "Réduisez le gaspillage alimentaire",
            "Optez pour des transports verts"
        ],
        'wellness_tips': [
            "Dormez 7-8h par nuit",
            "Gérez votre stress",
            "Maintenez un équilibre vie-travail"
        ]
    }
    
    # Si l'utilisateur est connecté, utiliser ses vraies données
    if request.user.is_authenticated:
        try:
            individu = Individu.objects.get(user=request.user)
            # Calculer les vraies données si disponibles
            ai_data.update({
                'bmi': individu.imc if individu.imc > 0 else 22.5,
                'wellness_score': 78,  # Pourrait être calculé depuis ScoreBienEtre
            })
            
            # Calories brûlées cette semaine
            from datetime import timedelta
            from django.utils import timezone
            week_ago = timezone.now() - timedelta(days=7)
            weekly_calories = ActiviteExercice.objects.filter(
                individu=individu, 
                date__gte=week_ago
            ).aggregate(Sum('calories_brulées'))['calories_brulées__sum'] or 0
            ai_data['weekly_calories'] = weekly_calories
            
            # Empreinte carbone (simulation basée sur les aliments)
            try:
                alimentation = individu.alimentation_set.first()
                if alimentation and alimentation.regime.aliments_recommandes.exists():
                    # Calcul simplifié de l'empreinte carbone
                    empreintes = []
                    for food in alimentation.regime.aliments_recommandes.all()[:5]:
                        try:
                            empreinte = EmpreinteCarbone.objects.get(aliment=food)
                            empreintes.append(empreinte.valeur)
                        except EmpreinteCarbone.DoesNotExist:
                            continue
                    if empreintes:
                        ai_data['carbon_footprint'] = sum(empreintes) / len(empreintes)
            except Exception:
                pass
                
        except Individu.DoesNotExist:
            pass
    
    context = {
        'stats': stats,
        'ai_data': ai_data,
        'page_title': 'EcoBites - Votre Compagnon Santé et Durabilité',
        'show_sidebar': False  # Pas de sidebar sur la page publique
    }
    
    return render(request, 'home.html', context)