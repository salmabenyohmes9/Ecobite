from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, Http404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from django.db.models import Avg, Count, Q
from django.core.paginator import Paginator
from django.db import models

# Import des modèles
from .models import (
    Aliment, RegimeAlimentaire, Alimentation, DurabilitéLifestyle,
    RoutineQuotidienne, EquilibreNutritif, NutrimentEssentiel
)

@login_required
def liste_aliments(request):
    """Liste de tous les aliments avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les aliments
    aliments = Aliment.objects.all().prefetch_related('nutriments')

    if search_query:
        aliments = aliments.filter(
            Q(nom__icontains=search_query) |
            Q(categorie__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'categorie':
        sort_field = 'categorie' if sort_order == 'asc' else '-categorie'
    elif sort_by == 'calories':
        sort_field = 'calories_aliment' if sort_order == 'asc' else '-calories_aliment'
    elif sort_by == 'score':
        sort_field = '-score_nutritionnel' if sort_order == 'desc' else 'score_nutritionnel'

    aliments = aliments.order_by(sort_field)

    # Pagination
    paginator = Paginator(aliments, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    categories_count = len(set(aliment.categorie for aliment in aliments))
    nutriments_count = NutrimentEssentiel.objects.count()

    return render(request, 'alimentation/liste_aliments.html', {
        'aliments': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'categories_count': categories_count,
        'nutriments_count': nutriments_count
    })

@login_required
def detail_aliment(request, id):
    """Détail d'un aliment"""
    aliment = get_object_or_404(Aliment, id=id)
    return render(request, 'alimentation/detail_aliment.html', {'aliment': aliment})

@login_required
def ajouter_aliment(request):
    """Ajout d'un aliment"""
    # Only staff may add global aliments
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission d\'ajouter un aliment.')
        return redirect('alimentationnutrition:liste_aliments')

    if request.method == 'POST':
        form = AlimentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aliment ajouté avec succès!')
            return redirect('alimentationnutrition:liste_aliments')
    else:
        form = AlimentForm()
    return render(request, 'alimentation/ajouter_aliment.html', {'form': form})

@login_required
def modifier_aliment(request, id):
    """Modification d'un aliment"""
    aliment = get_object_or_404(Aliment, id=id)
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission de modifier cet aliment.')
        return redirect('alimentationnutrition:detail_aliment', id=id)

    if request.method == 'POST':
        form = AlimentForm(request.POST, instance=aliment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aliment modifié avec succès!')
            return redirect('alimentationnutrition:detail_aliment', id=id)
    else:
        form = AlimentForm(instance=aliment)
    return render(request, 'alimentation/modifier_aliment.html', {'form': form, 'aliment': aliment})

@login_required
def supprimer_aliment(request, id):
    """Suppression d'un aliment avec vérification des contraintes"""
    try:
        aliment = get_object_or_404(Aliment, id=id)

        # Vérifier si des régimes utilisent cet aliment
        regimes_count = RegimeAlimentaire.objects.filter(aliments_recommandes=aliment).count()

        if regimes_count > 0:
            messages.error(request, f'Impossible de supprimer cet aliment car {regimes_count} régime(s) l\'utilisent.')
            return redirect('alimentationnutrition:detail_aliment', id=id)

        if not request.user.is_staff:
            messages.error(request, 'Vous n\'avez pas la permission de supprimer cet aliment.')
            return redirect('alimentationnutrition:detail_aliment', id=id)

        aliment.delete()
        messages.success(request, 'Aliment supprimé avec succès!')
        return redirect('alimentationnutrition:liste_aliments')

    except Http404:
        messages.error(request, f'L\'aliment avec l\'ID {id} n\'existe pas.')
        return redirect('alimentationnutrition:liste_aliments')

# ===== REGIME VIEWS =====

@login_required
def liste_regimes(request):
    """Liste de tous les régimes avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les régimes
    regimes = RegimeAlimentaire.objects.all().prefetch_related('aliments_recommandes')

    if search_query:
        regimes = regimes.filter(
            Q(nom__icontains=search_query) |
            Q(type_regime__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'type':
        sort_field = 'type_regime' if sort_order == 'asc' else '-type_regime'
    elif sort_by == 'aliments':
        # Tri par nombre d'aliments (nécessite annotation)
        regimes = regimes.annotate(aliments_count=Count('aliments_recommandes'))
        sort_field = 'aliments_count' if sort_order == 'asc' else '-aliments_count'

    regimes = regimes.order_by(sort_field)

    # Pagination
    paginator = Paginator(regimes, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    total_aliments = sum(regime.aliments_recommandes.count() for regime in regimes)
    total_participants = sum(regime.alimentation_set.count() for regime in regimes)
    types_count = len(set(regime.type_regime for regime in regimes))

    return render(request, 'alimentation/liste_regimes.html', {
        'regimes': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'total_aliments': total_aliments,
        'total_participants': total_participants,
        'types_count': types_count
    })

@login_required
def detail_regime(request, id):
    """Détail d'un régime"""
    regime = get_object_or_404(RegimeAlimentaire, id=id)
    alimentations_count = Alimentation.objects.filter(regime=regime).count()
    return render(request, 'alimentation/detail_regime.html', {
        'regime': regime,
        'alimentations_count': alimentations_count
    })

@login_required
def ajouter_regime(request):
    """Ajout d'un régime"""
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission d\'ajouter un régime.')
        return redirect('alimentationnutrition:liste_regimes')

    if request.method == 'POST':
        form = RegimeAlimentaireForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Régime ajouté avec succès!')
            return redirect('alimentationnutrition:liste_regimes')
    else:
        form = RegimeAlimentaireForm()
    return render(request, 'alimentation/ajouter_regime.html', {'form': form})

@login_required
def modifier_regime(request, id):
    """Modification d'un régime"""
    regime = get_object_or_404(RegimeAlimentaire, id=id)
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission de modifier ce régime.')
        return redirect('alimentationnutrition:detail_regime', id=id)

    if request.method == 'POST':
        form = RegimeAlimentaireForm(request.POST, instance=regime)
        if form.is_valid():
            form.save()
            messages.success(request, 'Régime modifié avec succès!')
            return redirect('alimentationnutrition:detail_regime', id=id)
    else:
        form = RegimeAlimentaireForm(instance=regime)
    return render(request, 'alimentation/modifier_regime.html', {'form': form, 'regime': regime})

@login_required
def supprimer_regime(request, id):
    """Suppression d'un régime avec vérification des contraintes"""
    try:
        regime = get_object_or_404(RegimeAlimentaire, id=id)

        # Vérifier si des alimentations utilisent ce régime
        alimentations_count = Alimentation.objects.filter(regime=regime).count()

        if alimentations_count > 0:
            messages.error(request, f'Impossible de supprimer ce régime car {alimentations_count} individu(s) le suivent.')
            return redirect('alimentationnutrition:detail_regime', id=id)

        if not request.user.is_staff:
            messages.error(request, 'Vous n\'avez pas la permission de supprimer ce régime.')
            return redirect('alimentationnutrition:detail_regime', id=id)

        regime.delete()
        messages.success(request, 'Régime supprimé avec succès!')
        return redirect('alimentationnutrition:liste_regimes')

    except Http404:
        messages.error(request, f'Le régime avec l\'ID {id} n\'existe pas.')
        return redirect('alimentationnutrition:liste_regimes')

# ===== DURABILITE LIFESTYLE VIEWS =====

@login_required
def liste_durabilite(request):
    """Liste de tous les aspects de durabilité avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les durabilités
    durabilites = DurabilitéLifestyle.objects.all().order_by('type_durabilite', 'nom')

    if search_query:
        durabilites = durabilites.filter(
            Q(nom__icontains=search_query) |
            Q(type_durabilite__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'type':
        sort_field = 'type_durabilite' if sort_order == 'asc' else '-type_durabilite'
    elif sort_by == 'empreinte':
        sort_field = 'empreinte_carbone' if sort_order == 'asc' else '-empreinte_carbone'
    elif sort_by == 'saison':
        sort_field = 'saisonnalite' if sort_order == 'asc' else '-saisonnalite'
    elif sort_by == 'routines':
        # Tri par nombre de routines (nécessite annotation)
        durabilites = durabilites.annotate(routines_count=Count('routines'))
        sort_field = 'routines_count' if sort_order == 'asc' else '-routines_count'

    durabilites = durabilites.order_by(sort_field)

    # Pagination
    paginator = Paginator(durabilites, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/liste.html' if is_direct_route else 'alimentation/liste_durabilite_cards_new.html', {
        'durabilites': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'is_direct_route': is_direct_route
    })

@login_required
def detail_durabilite(request, id):
    """Détail d'un aspect de durabilité"""
    durabilite = get_object_or_404(DurabilitéLifestyle, id=id)
    routines_count = RoutineQuotidienne.objects.filter(durabilite=durabilite).count()

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/detail.html' if is_direct_route else 'alimentation/detail_durabilite_cards.html', {
        'durabilite': durabilite,
        'routines_count': routines_count
    })

class DurabiliteLifestyleForm(forms.ModelForm):
    class Meta:
        model = DurabilitéLifestyle
        fields = ['nom', 'type_durabilite', 'empreinte_carbone', 'saisonnalite', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Pommes bio locales'}),
            'type_durabilite': forms.Select(attrs={'class': 'form-select'}),
            'empreinte_carbone': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '0.5'}),
            'saisonnalite': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description optionnelle...'}),
        }

@login_required
def ajouter_durabilite(request):
    """Ajout d'un aspect de durabilité"""
    # Only staff may add global durabilite entries
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission d\'ajouter un aspect de durabilité.')
        return redirect('alimentationnutrition:liste_durabilite')

    if request.method == 'POST':
        form = DurabiliteLifestyleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aspect de durabilité ajouté avec succès!')
            return redirect('alimentationnutrition:liste_durabilite')
    else:
        form = DurabiliteLifestyleForm()

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/ajouter.html' if is_direct_route else 'alimentation/ajouter_durabilite_cards.html', {'form': form})

@login_required
def modifier_durabilite(request, id):
    """Modification d'un aspect de durabilité"""
    durabilite = get_object_or_404(DurabilitéLifestyle, id=id)
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission de modifier cet aspect de durabilité.')
        return redirect('alimentationnutrition:detail_durabilite', id=id)

    if request.method == 'POST':
        form = DurabiliteLifestyleForm(request.POST, instance=durabilite)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aspect de durabilité modifié avec succès!')
            return redirect('alimentationnutrition:detail_durabilite', id=id)
    else:
        form = DurabiliteLifestyleForm(instance=durabilite)

    # Compter les routines qui utilisent cette durabilité
    routines_count = RoutineQuotidienne.objects.filter(durabilite=durabilite).count()

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/modifier.html' if is_direct_route else 'alimentation/modifier_durabilite_cards.html', {'form': form, 'durabilite': durabilite})

@login_required
def supprimer_durabilite(request, id):
    """Suppression d'un aspect de durabilité avec vérification des contraintes"""
    try:
        durabilite = get_object_or_404(DurabilitéLifestyle, id=id)

        # Vérifier si des routines utilisent cette durabilité
        routines_count = RoutineQuotidienne.objects.filter(durabilite=durabilite).count()

        if routines_count > 0:
            messages.error(request, f'Impossible de supprimer cet aspect car {routines_count} routine(s) l\'utilisent.')
            return redirect('alimentationnutrition:detail_durabilite', id=id)

        if request.method == 'POST':
            if not request.user.is_staff:
                messages.error(request, 'Vous n\'avez pas la permission de supprimer cet aspect de durabilité.')
                return redirect('alimentationnutrition:detail_durabilite', id=id)

            durabilite.delete()
            messages.success(request, 'Aspect de durabilité supprimé avec succès!')
            return redirect('alimentationnutrition:liste_durabilite')

        # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
        is_direct_route = request.path.startswith('/durabilite/')

        return render(request, 'durabilite/supprimer.html' if is_direct_route else 'alimentation/supprimer_durabilite_cards.html', {'durabilite': durabilite})

    except Http404:
        messages.error(request, f'L\'aspect de durabilité avec l\'ID {id} n\'existe pas.')
        return redirect('alimentationnutrition:liste_durabilite')

# ===== ROUTINE QUOTIDIENNE VIEWS =====

@login_required
def liste_routines(request):
    """Liste de toutes les routines quotidiennes avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les routines
    routines = RoutineQuotidienne.objects.all().select_related('durabilite').order_by('frequence', 'nom')

    if search_query:
        routines = routines.filter(
            Q(nom__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(durabilite__nom__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'frequence':
        sort_field = 'frequence' if sort_order == 'asc' else '-frequence'
    elif sort_by == 'duree':
        sort_field = 'duree' if sort_order == 'asc' else '-duree'
    elif sort_by == 'durabilite':
        sort_field = 'durabilite__nom' if sort_order == 'asc' else '-durabilite__nom'
    elif sort_by == 'actif':
        sort_field = 'actif' if sort_order == 'asc' else '-actif'

    routines = routines.order_by(sort_field)

    # Pagination
    paginator = Paginator(routines, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/routines.html' if is_direct_route else 'alimentation/liste_routines_cards.html', {
        'routines': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'is_direct_route': is_direct_route
    })

@login_required
def detail_routine(request, id):
    """Détail d'une routine quotidienne"""
    routine = get_object_or_404(RoutineQuotidienne, id=id)

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/detail_routine.html' if is_direct_route else 'alimentation/detail_routine_cards.html', {'routine': routine})

class RoutineQuotidienneForm(forms.ModelForm):
    class Meta:
        model = RoutineQuotidienne
        fields = ['nom', 'frequence', 'jour_semaine', 'duree', 'description', 'durabilite', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Tri des déchets'}),
            'frequence': forms.Select(attrs={'class': 'form-select'}),
            'jour_semaine': forms.Select(attrs={'class': 'form-select'}),
            'duree': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '30'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description de la routine...'}),
            'durabilite': forms.Select(attrs={'class': 'form-select'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class AlimentForm(forms.ModelForm):
    class Meta:
        model = Aliment
        fields = ['nom', 'categorie', 'calories_aliment', 'proteines', 'glucides', 'lipides', 'nutriments']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Pomme'}),
            'categorie': forms.Select(attrs={'class': 'form-select'}),
            'calories_aliment': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '52'}),
            'proteines': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '0.3'}),
            'glucides': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '14'}),
            'lipides': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '0.2'}),
            'nutriments': forms.SelectMultiple(attrs={'class': 'form-select'}),
        }

class RegimeAlimentaireForm(forms.ModelForm):
    class Meta:
        model = RegimeAlimentaire
        fields = ['nom', 'type_regime', 'description', 'aliments_recommandes']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Régime Méditerranéen'}),
            'type_regime': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description du régime...'}),
            'aliments_recommandes': forms.SelectMultiple(attrs={'class': 'form-select'}),
        }

class EquilibreNutritifForm(forms.ModelForm):
    class Meta:
        model = EquilibreNutritif
        fields = ['apport_quotidien_recommandé', 'apport_micro_nutriments', 'apport_energetique']
        widgets = {
            'apport_quotidien_recommandé': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Recommandations nutritionnelles...'}),
            'apport_micro_nutriments': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Apports en micronutriments...'}),
            'apport_energetique': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '2000'}),
        }

@login_required
def ajouter_routine(request):
    """Ajout d'une routine quotidienne"""
    if request.method == 'POST':
        form = RoutineQuotidienneForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Routine quotidienne ajoutée avec succès!')
            return redirect('alimentationnutrition:liste_routines')
    else:
        form = RoutineQuotidienneForm()

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/ajouter_routine.html' if is_direct_route else 'alimentation/ajouter_routine_cards.html', {'form': form})

@login_required
def modifier_routine(request, id):
    """Modification d'une routine quotidienne"""
    routine = get_object_or_404(RoutineQuotidienne, id=id)
    if request.method == 'POST':
        form = RoutineQuotidienneForm(request.POST, instance=routine)
        if form.is_valid():
            form.save()
            messages.success(request, 'Routine quotidienne modifiée avec succès!')
            return redirect('alimentationnutrition:detail_routine', id=id)
    else:
        form = RoutineQuotidienneForm(instance=routine)

    # Détecter si on est sur la route directe /durabilite/ ou /alimentation/durabilite/
    is_direct_route = request.path.startswith('/durabilite/')

    return render(request, 'durabilite/modifier_routine.html' if is_direct_route else 'alimentation/modifier_routine_cards.html', {'form': form, 'routine': routine})

@login_required
def supprimer_routine(request, id):
    """Suppression d'une routine quotidienne"""
    try:
        routine = get_object_or_404(RoutineQuotidienne, id=id)
        routine.delete()
        messages.success(request, 'Routine quotidienne supprimée avec succès!')
        return redirect('alimentationnutrition:liste_routines')

    except Http404:
        messages.error(request, f'La routine avec l\'ID {id} n\'existe pas.')
# ===== EQUILIBRE NUTRITIF VIEWS =====

@login_required
def liste_equilibres(request):
    """Liste de tous les équilibres nutritifs avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'alimentation__individu__nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les équilibres
    equilibres = EquilibreNutritif.objects.all().select_related('alimentation__individu', 'alimentation__regime')

    if search_query:
        equilibres = equilibres.filter(
            Q(alimentation__individu__nom__icontains=search_query) |
            Q(alimentation__regime__nom__icontains=search_query) |
            Q(apport_quotidien_recommandé__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'individu':
        sort_field = 'alimentation__individu__nom' if sort_order == 'asc' else '-alimentation__individu__nom'
    elif sort_by == 'regime':
        sort_field = 'alimentation__regime__nom' if sort_order == 'asc' else '-alimentation__regime__nom'
    elif sort_by == 'energetique':
        sort_field = 'apport_energetique' if sort_order == 'asc' else '-apport_energetique'

    equilibres = equilibres.order_by(sort_field)

    # Pagination
    paginator = Paginator(equilibres, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    total_equilibres = equilibres.count()
    avg_energetique = equilibres.aggregate(avg=Avg('apport_energetique'))['avg'] or 0

    return render(request, 'alimentation/liste_equilibres.html', {
        'equilibres': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'total_equilibres': total_equilibres,
        'avg_energetique': avg_energetique
    })

@login_required
def detail_equilibre(request, id):
    """Détail d'un équilibre nutritif"""
    equilibre = get_object_or_404(EquilibreNutritif, id=id)
    return render(request, 'alimentation/detail_equilibre.html', {'equilibre': equilibre})

@login_required
def ajouter_equilibre(request):
    """Ajout d'un équilibre nutritif"""
    if request.method == 'POST':
        form = EquilibreNutritifForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Équilibre nutritif ajouté avec succès!')
            return redirect('alimentationnutrition:liste_equilibres')
    else:
        form = EquilibreNutritifForm()
    return render(request, 'alimentation/ajouter_equilibre.html', {'form': form})

@login_required
def modifier_equilibre(request, id):
    """Modification d'un équilibre nutritif"""
    equilibre = get_object_or_404(EquilibreNutritif, id=id)
    if request.method == 'POST':
        form = EquilibreNutritifForm(request.POST, instance=equilibre)
        if form.is_valid():
            form.save()
            messages.success(request, 'Équilibre nutritif modifié avec succès!')
            return redirect('alimentationnutrition:detail_equilibre', id=id)
    else:
        form = EquilibreNutritifForm(instance=equilibre)
    return render(request, 'alimentation/modifier_equilibre.html', {'form': form, 'equilibre': equilibre})

@login_required
def supprimer_equilibre(request, id):
    """Suppression d'un équilibre nutritif avec vérification des contraintes"""
    try:
        equilibre = get_object_or_404(EquilibreNutritif, id=id)

        # Vérifier si des recommandations utilisent cet équilibre
        recommandations_count = equilibre.recommandationhybride_set.count()

        if recommandations_count > 0:
            messages.error(request, f'Impossible de supprimer cet équilibre car {recommandations_count} recommandation(s) l\'utilisent.')
            return redirect('alimentationnutrition:detail_equilibre', id=id)

        if request.method == 'POST':
            equilibre.delete()
            messages.success(request, 'Équilibre nutritif supprimé avec succès!')
            return redirect('alimentationnutrition:liste_equilibres')

        return render(request, 'alimentation/supprimer_equilibre.html', {'equilibre': equilibre})

    except Http404:
        messages.error(request, f'L\'équilibre nutritif avec l\'ID {id} n\'existe pas.')
        return redirect('alimentationnutrition:liste_equilibres')

# ===== API VIEWS =====

def api_aliments(request):
    """API pour les aliments"""
    aliments = Aliment.objects.all().values('id', 'nom', 'categorie', 'calories_aliment')
    return JsonResponse(list(aliments), safe=False)

def api_durabilite(request):
    """API pour les aspects de durabilité"""
    durabilites = DurabilitéLifestyle.objects.all().values(
        'id', 'nom', 'type_durabilite', 'empreinte_carbone', 'saisonnalite'
    )
    return JsonResponse(list(durabilites), safe=False)

def api_routines(request):
    """API pour les routines quotidiennes"""
    routines = RoutineQuotidienne.objects.all().select_related('durabilite').values(
        'id', 'nom', 'frequence', 'jour_semaine', 'duree', 'actif', 'durabilite__nom'
    )
    return JsonResponse(list(routines), safe=False)