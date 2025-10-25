from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import ScoreBienEtre, RecommandationHybride, PlanExercice, PlanNutritionnel, PlanDurable
from .forms import ScoreBienEtreForm, RecommandationHybrideForm
from django.db.models import Avg, Count, Q
from datetime import datetime, timedelta
@login_required
def liste_scores(request):
    scores = ScoreBienEtre.objects.all().select_related('individu')
    return render(request, 'recommandation/liste_scores.html', {'scores': scores})

@login_required
def liste_recommandations(request):
    recommandations = RecommandationHybride.objects.all().select_related(
        'individu', 'plan_exercice', 'plan_nutritionnel', 'plan_durable'
    )
    return render(request, 'recommandation/liste_recommandations.html', {'recommandations': recommandations})

@login_required
def ajouter_score(request):
    if request.method == 'POST':
        form = ScoreBienEtreForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('recommandation:liste_scores')
    else:
        form = ScoreBienEtreForm()
    return render(request, 'recommandation/ajouter_score.html', {'form': form})

@login_required
def ajouter_recommandation(request):
    if request.method == 'POST':
        form = RecommandationHybrideForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('recommandation:liste_recommandations')
    else:
        form = RecommandationHybrideForm()
    return render(request, 'recommandation/ajouter_recommandation.html', {'form': form})

def api_scores(request):
    scores = ScoreBienEtre.objects.all().values('id', 'individu__nom', 'score_physique', 'score_nutritionnel')
    return JsonResponse(list(scores), safe=False)

def liste_scores(request):
    scores = ScoreBienEtre.objects.all().select_related('individu')
    
    # Statistiques
    stats = {
        'avg_physique': scores.aggregate(avg=Avg('score_physique'))['avg'] or 0,
        'avg_nutritionnel': scores.aggregate(avg=Avg('score_nutritionnel'))['avg'] or 0,
        'avg_total': scores.aggregate(avg=Avg('score_physique') + Avg('score_nutritionnel'))['avg'] or 0,
    }
    
    return render(request, 'recommandation/liste_scores.html', {
        'scores': scores,
        'stats': stats
    })

def liste_recommandations(request):
    recommandations = RecommandationHybride.objects.all().select_related(
        'individu', 'plan_exercice', 'plan_nutritionnel', 'plan_durable', 'equilibre_nutritif', 'durabilite_lifestyle'
    )
    
    # Statistiques
    week_ago = datetime.now() - timedelta(days=7)
    stats = {
        'total_recommandations': recommandations.count(),
        'high_priority': recommandations.filter(priorite__gte=8).count(),
        'avg_priority': recommandations.aggregate(avg=Avg('priorite'))['avg'] or 0,
        'recent_count': recommandations.filter(date_recommandation__gte=week_ago).count(),
    }
    
    return render(request, 'recommandation/liste_recommandations.html', {
        'recommandations': recommandations,
        'stats': stats
    })