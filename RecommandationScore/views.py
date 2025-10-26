from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import ScoreBienEtre, RecommandationHybride, PlanExercice, PlanNutritionnel, PlanDurable
from .forms import ScoreBienEtreForm, RecommandationHybrideForm
from django.db.models import Avg, Count, Q, F
from django.core.paginator import Paginator
from datetime import datetime, timedelta

@login_required
def liste_scores(request):
    """Liste de tous les scores avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'individu__nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les scores
    scores = ScoreBienEtre.objects.all().select_related('individu')

    if search_query:
        scores = scores.filter(
            Q(individu__nom__icontains=search_query) |
            Q(individu__prenom__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'individu':
        sort_field = 'individu__nom' if sort_order == 'asc' else '-individu__nom'
    elif sort_by == 'physique':
        sort_field = 'score_physique' if sort_order == 'asc' else '-score_physique'
    elif sort_by == 'nutritionnel':
        sort_field = 'score_nutritionnel' if sort_order == 'asc' else '-score_nutritionnel'
    elif sort_by == 'total':
        # Tri par score total calculé
        scores = scores.annotate(total_score=(F('score_physique') + F('score_nutritionnel')) / 2)
        sort_field = 'total_score' if sort_order == 'asc' else '-total_score'

    scores = scores.order_by(sort_field)

    # Pagination
    paginator = Paginator(scores, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques
    stats = {
        'avg_physique': scores.aggregate(avg=Avg('score_physique'))['avg'] or 0,
        'avg_nutritionnel': scores.aggregate(avg=Avg('score_nutritionnel'))['avg'] or 0,
        'avg_total': scores.aggregate(avg=(Avg('score_physique') + Avg('score_nutritionnel')) / 2)['avg'] or 0,
    }

    return render(request, 'recommandation/liste_scores.html', {
        'scores': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'stats': stats
    })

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
def liste_recommandations(request):
    """Liste de toutes les recommandations avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'individu__nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les recommandations
    recommandations = RecommandationHybride.objects.all().select_related(
        'individu', 'plan_exercice', 'plan_nutritionnel', 'plan_durable', 'equilibre_nutritif', 'durabilite_lifestyle'
    )

    if search_query:
        recommandations = recommandations.filter(
            Q(individu__nom__icontains=search_query) |
            Q(individu__prenom__icontains=search_query) |
            Q(plan_exercice__nom__icontains=search_query) |
            Q(plan_nutritionnel__nom__icontains=search_query) |
            Q(plan_durable__nom__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'individu':
        sort_field = 'individu__nom' if sort_order == 'asc' else '-individu__nom'
    elif sort_by == 'priorite':
        sort_field = 'priorite' if sort_order == 'asc' else '-priorite'
    elif sort_by == 'date':
        sort_field = 'date_recommandation' if sort_order == 'asc' else '-date_recommandation'
    elif sort_by == 'exercice':
        sort_field = 'plan_exercice__nom' if sort_order == 'asc' else '-plan_exercice__nom'
    elif sort_by == 'nutrition':
        sort_field = 'plan_nutritionnel__nom' if sort_order == 'asc' else '-plan_nutritionnel__nom'
    elif sort_by == 'durable':
        sort_field = 'plan_durable__nom' if sort_order == 'asc' else '-plan_durable__nom'

    recommandations = recommandations.order_by(sort_field)

    # Pagination
    paginator = Paginator(recommandations, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques
    week_ago = datetime.now() - timedelta(days=7)
    stats = {
        'total_recommandations': recommandations.count(),
        'high_priority': recommandations.filter(priorite__gte=8).count(),
        'avg_priority': recommandations.aggregate(avg=Avg('priorite'))['avg'] or 0,
        'recent_count': recommandations.filter(date_recommandation__gte=week_ago).count(),
    }

    return render(request, 'recommandation/liste_recommandations.html', {
        'recommandations': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'stats': stats
    })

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

@login_required
def supprimer_recommandation(request, pk):
    recommandation = get_object_or_404(RecommandationHybride, pk=pk)
    if request.method == 'POST':
        recommandation.delete()
        return redirect('recommandation:liste_recommandations')
    return render(request, 'recommandation/confirmer_suppression.html', {'recommandation': recommandation})

@login_required
def modifier_recommandation(request, pk):
    recommandation = get_object_or_404(RecommandationHybride, pk=pk)
    if request.method == 'POST':
        form = RecommandationHybrideForm(request.POST, instance=recommandation)
        if form.is_valid():
            form.save()
            return redirect('recommandation:liste_recommandations')
    else:
        form = RecommandationHybrideForm(instance=recommandation)
    return render(request, 'recommandation/modifier_recommandation.html', {'form': form, 'recommandation': recommandation})