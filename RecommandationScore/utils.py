"""
Utilitaires pour le calcul automatique des scores de bien-être
"""
from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import ScoreBienEtre
from ActivityExercice.models import ActiviteExercice
from AlimentationNutrition.models import Alimentation, EquilibreNutritif
from userprofil.models import Individu, HistoriqueProgres


def calculer_score_physique(individu):
    """
    Calcule le score physique (0-100) basé sur:
    - Fréquence d'activité (40 points)
    - Durée totale d'exercice (30 points)
    - Intensité moyenne (20 points)
    - Calories brûlées (10 points)
    """
    # Activités des 30 derniers jours
    date_limite = timezone.now() - timedelta(days=30)
    activites = ActiviteExercice.objects.filter(
        individu=individu,
        date__gte=date_limite
    )
    
    if not activites.exists():
        return 0.0
    
    score = 0.0
    
    # 1. Fréquence d'activité (40 points)
    nombre_activites = activites.count()
    if nombre_activites >= 20:  # ~5 fois par semaine
        score += 40
    elif nombre_activites >= 12:  # ~3 fois par semaine
        score += 30
    elif nombre_activites >= 8:  # ~2 fois par semaine
        score += 20
    elif nombre_activites >= 4:  # ~1 fois par semaine
        score += 10
    else:
        score += 5
    
    # 2. Durée totale d'exercice (30 points)
    duree_totale = activites.aggregate(Sum('duree_exercice'))['duree_exercice__sum'] or 0
    if duree_totale >= 600:  # 10h par mois
        score += 30
    elif duree_totale >= 450:  # 7.5h par mois
        score += 25
    elif duree_totale >= 300:  # 5h par mois
        score += 20
    elif duree_totale >= 150:  # 2.5h par mois
        score += 15
    else:
        score += min(15, (duree_totale / 150) * 15)
    
    # 3. Intensité moyenne (20 points)
    intensites = activites.values_list('intensite_exercice', flat=True)
    intensite_score = 0
    for intensite in intensites:
        if intensite == 'intense':
            intensite_score += 3
        elif intensite == 'moderee':
            intensite_score += 2
        else:
            intensite_score += 1
    
    intensite_moyenne = intensite_score / nombre_activites if nombre_activites > 0 else 0
    score += min(20, (intensite_moyenne / 3) * 20)
    
    # 4. Calories brûlées (10 points)
    calories_totales = activites.aggregate(Sum('calories_brulées'))['calories_brulées__sum'] or 0
    if calories_totales >= 3000:  # Objectif mensuel
        score += 10
    else:
        score += min(10, (calories_totales / 3000) * 10)
    
    return round(min(100, score), 2)


def calculer_score_nutritionnel(individu):
    """
    Calcule le score nutritionnel (0-100) basé sur:
    - IMC dans la plage normale (40 points)
    - Équilibre nutritif (30 points)
    - Variété alimentaire (20 points)
    - Régime adapté (10 points)
    """
    score = 0.0
    
    # 1. IMC dans la plage normale (40 points)
    imc = individu.imc
    if 18.5 <= imc < 25:
        score += 40  # IMC normal
    elif 17 <= imc < 18.5 or 25 <= imc < 27:
        score += 30  # Légèrement hors norme
    elif 16 <= imc < 17 or 27 <= imc < 30:
        score += 20  # Modérément hors norme
    else:
        score += 10  # Significativement hors norme
    
    # 2. Équilibre nutritif (30 points)
    try:
        alimentation = individu.alimentation_set.first()
        if alimentation:
            equilibre = alimentation.equilibrenutritif_set.first()
            if equilibre:
                # Vérifier l'apport énergétique
                apport = equilibre.apport_energetique
                if 1800 <= apport <= 2500:
                    score += 30
                elif 1500 <= apport < 1800 or 2500 < apport <= 3000:
                    score += 20
                else:
                    score += 10
            else:
                score += 15  # Partial credit for having alimentation
        else:
            score += 5
    except Exception:
        score += 5
    
    # 3. Variété alimentaire (20 points)
    try:
        alimentation = individu.alimentation_set.first()
        if alimentation and alimentation.regime:
            nombre_aliments = alimentation.regime.aliments_recommandes.count()
            if nombre_aliments >= 15:
                score += 20
            elif nombre_aliments >= 10:
                score += 15
            elif nombre_aliments >= 5:
                score += 10
            else:
                score += 5
        else:
            score += 5
    except Exception:
        score += 5
    
    # 4. Régime adapté à l'objectif (10 points)
    try:
        alimentation = individu.alimentation_set.first()
        if alimentation and alimentation.regime:
            score += 10
        else:
            score += 5
    except Exception:
        score += 5
    
    return round(min(100, score), 2)


def calculer_et_sauvegarder_scores(individu):
    """
    Calcule et sauvegarde les scores de bien-être pour un individu
    Retourne l'objet ScoreBienEtre créé ou mis à jour
    """
    score_physique = calculer_score_physique(individu)
    score_nutritionnel = calculer_score_nutritionnel(individu)
    
    # Créer ou mettre à jour le score
    score_bien_etre, created = ScoreBienEtre.objects.update_or_create(
        individu=individu,
        defaults={
            'score_physique': score_physique,
            'score_nutritionnel': score_nutritionnel,
        }
    )
    
    # Sauvegarder l'historique pour les graphiques
    HistoriqueProgres.objects.create(
        individu=individu,
        type_progres='score_physique',
        valeur=score_physique
    )
    
    HistoriqueProgres.objects.create(
        individu=individu,
        type_progres='score_nutritionnel',
        valeur=score_nutritionnel
    )
    
    HistoriqueProgres.objects.create(
        individu=individu,
        type_progres='score_bien_etre',
        valeur=score_bien_etre.score_total
    )
    
    return score_bien_etre


def obtenir_historique_scores(individu, jours=30):
    """
    Récupère l'historique des scores pour les graphiques
    Retourne un dictionnaire avec les données pour chaque type de score
    """
    date_limite = timezone.now() - timedelta(days=jours)
    
    historique = {
        'score_physique': [],
        'score_nutritionnel': [],
        'score_bien_etre': [],
        'dates': []
    }
    
    # Récupérer l'historique du score physique
    progres_physique = HistoriqueProgres.objects.filter(
        individu=individu,
        type_progres='score_physique',
        date__gte=date_limite
    ).order_by('date')
    
    for progres in progres_physique:
        historique['score_physique'].append(progres.valeur)
        historique['dates'].append(progres.date.strftime('%d/%m'))
    
    # Récupérer l'historique du score nutritionnel
    progres_nutritionnel = HistoriqueProgres.objects.filter(
        individu=individu,
        type_progres='score_nutritionnel',
        date__gte=date_limite
    ).order_by('date')
    
    for progres in progres_nutritionnel:
        historique['score_nutritionnel'].append(progres.valeur)
    
    # Récupérer l'historique du score global
    progres_global = HistoriqueProgres.objects.filter(
        individu=individu,
        type_progres='score_bien_etre',
        date__gte=date_limite
    ).order_by('date')
    
    for progres in progres_global:
        historique['score_bien_etre'].append(progres.valeur)
    
    return historique
