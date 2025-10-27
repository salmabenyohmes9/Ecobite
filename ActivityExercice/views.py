from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, Http404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from django.db.models import Avg, Count, Q
from django.core.paginator import Paginator
from .models import TypeExercice, ActiviteExercice
from .forms import ActiviteExerciceForm

# ===== ACTIVITEEXERCICE VIEWS =====

@login_required
def liste_activites(request):
    """Liste de toutes les activités avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'date')
    sort_order = request.GET.get('order', 'desc')

    # Filtrer les activités
    # If the user is staff show all; otherwise show only activities created by staff (admin-made activities)
    if request.user.is_staff:
        activites = ActiviteExercice.objects.all().select_related('individu', 'type_exercice')
    else:
        # Show activities whose owner user is staff (admin-created activities)
        activites = ActiviteExercice.objects.filter(individu__user__is_staff=True).select_related('individu', 'type_exercice')

    if search_query:
        activites = activites.filter(
            Q(individu__nom__icontains=search_query) |
            Q(individu__user__username__icontains=search_query) |
            Q(type_exercice__nom__icontains=search_query) |
            Q(intensite_exercice__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'date':
        sort_field = 'date' if sort_order == 'asc' else '-date'
    elif sort_by == 'individu':
        sort_field = 'individu__nom' if sort_order == 'asc' else '-individu__nom'
    elif sort_by == 'type':
        sort_field = 'type_exercice__nom' if sort_order == 'asc' else '-type_exercice__nom'
    elif sort_by == 'duree':
        sort_field = 'duree_exercice' if sort_order == 'asc' else '-duree_exercice'
    elif sort_by == 'intensite':
        sort_field = 'intensite_exercice' if sort_order == 'asc' else '-intensite_exercice'
    elif sort_by == 'calories':
        sort_field = 'calories_brulées' if sort_order == 'asc' else '-calories_brulées'

    activites = activites.order_by(sort_field)

    # Pagination
    paginator = Paginator(activites, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    types_count = TypeExercice.objects.count()
    individus_count = len(set(activite.individu.id for activite in activites))
    total_calories = sum(activite.calories_brulées for activite in activites)

    return render(request, 'activity/liste_activites.html', {
        'activites': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'types_count': types_count,
        'individus_count': individus_count,
        'total_calories': total_calories
    })

@login_required
def detail_activite(request, id):
    activite = get_object_or_404(ActiviteExercice, id=id)
    return render(request, 'activity/detail_activite.html', {'activite': activite})

@login_required
def ajouter_activite(request):
    # Only staff may add activities in the system (admin-maintained activities)
    if not request.user.is_staff:
        messages.error(request, 'Seuls les administrateurs peuvent ajouter des activités.')
        return redirect('activity:liste_activites')

    if request.method == 'POST':
        form = ActiviteExerciceForm(request.POST)
        if form.is_valid():
            activite = form.save()
            messages.success(request, 'Activité ajoutée avec succès!')
            return redirect('activity:liste_activites')
    else:
        form = ActiviteExerciceForm()

    return render(request, 'activity/ajouter_activite.html', {'form': form})

@login_required
def modifier_activite(request, id):
    activite = get_object_or_404(ActiviteExercice, id=id)
    # Only staff can edit activities (users cannot modify admin-created activities)
    if not request.user.is_staff:
        messages.error(request, 'Vous n\'avez pas la permission de modifier cette activité.')
        return redirect('activity:detail_activite', id=id)

    # For non-staff, use the restricted form to avoid changing the individu
    from .forms import ActiviteExerciceUserForm

    if request.method == 'POST':
        if request.user.is_staff:
            form = ActiviteExerciceForm(request.POST, instance=activite)
        else:
            form = ActiviteExerciceUserForm(request.POST, instance=activite)

        if form.is_valid():
            inst = form.save(commit=False)
            # ensure individue ownership can't be changed by non-staff
            if not request.user.is_staff:
                inst.individu = request.user.individu
            inst.save()
            messages.success(request, 'Activité modifiée avec succès!')
            return redirect('activity:detail_activite', id=id)
    else:
        form = ActiviteExerciceForm(instance=activite) if request.user.is_staff else ActiviteExerciceUserForm(instance=activite)

    return render(request, 'activity/modifier_activite.html', {'form': form, 'activite': activite})

@login_required
def supprimer_activite(request, id):
    try:
        activite = get_object_or_404(ActiviteExercice, id=id)
        # Only staff may delete activities
        if not request.user.is_staff:
            messages.error(request, 'Vous n\'avez pas la permission de supprimer cette activité.')
            return redirect('activity:detail_activite', id=id)

        activite.delete()
        messages.success(request, 'Activité supprimée avec succès!')
        return redirect('activity:liste_activites')
    except Http404:
        messages.error(request, f'L\'activité avec l\'ID {id} n\'existe pas ou a déjà été supprimée.')
        return redirect('activity:liste_activites')

# ===== TYPEEXERCICE VIEWS (CRUD) =====

@login_required
def liste_types_exercice(request):
    """Liste de tous les types d'exercice avec recherche, tri et pagination"""
    # Récupérer les paramètres de recherche et tri
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'nom')
    sort_order = request.GET.get('order', 'asc')

    # Filtrer les types d'exercice
    types_exercice = TypeExercice.objects.all()

    if search_query:
        types_exercice = types_exercice.filter(
            Q(nom__icontains=search_query) |
            Q(type_exercice__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Appliquer le tri
    sort_field = sort_by if sort_order == 'asc' else f'-{sort_by}'
    if sort_by == 'nom':
        sort_field = 'nom' if sort_order == 'asc' else '-nom'
    elif sort_by == 'type':
        sort_field = 'type_exercice' if sort_order == 'asc' else '-type_exercice'
    elif sort_by == 'activites':
        # Tri par nombre d'activités (nécessite annotation)
        types_exercice = types_exercice.annotate(activites_count=Count('activiteexercice'))
        sort_field = 'activites_count' if sort_order == 'asc' else '-activites_count'

    types_exercice = types_exercice.order_by(sort_field)

    # Pagination
    paginator = Paginator(types_exercice, 12)  # 12 éléments par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistiques pour le template
    total_activites = sum(type_exercice.activiteexercice_set.count() for type_exercice in types_exercice)
    types_with_activites = types_exercice.filter(activiteexercice__isnull=False).distinct().count()

    return render(request, 'activity/liste_types_exercice.html', {
        'types_exercice': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'total_activites': total_activites,
        'types_with_activites': types_with_activites
    })

@login_required
def detail_type_exercice(request, id):
    type_exercice = get_object_or_404(TypeExercice, id=id)
    # Compter les activités qui utilisent ce type
    activites_count = ActiviteExercice.objects.filter(type_exercice=type_exercice).count()
    return render(request, 'activity/detail_type_exercice.html', {
        'type_exercice': type_exercice,
        'activites_count': activites_count
    })

class TypeExerciceForm(forms.ModelForm):
    class Meta:
        model = TypeExercice
        fields = ['nom', 'type_exercice', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Course à pied'}),
            'type_exercice': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description optionnelle...'}),
        }

@login_required
def ajouter_type_exercice(request):
    if request.method == 'POST':
        form = TypeExerciceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Type d\'exercice ajouté avec succès!')
            return redirect('activity:liste_types_exercice')
    else:
        form = TypeExerciceForm()
    return render(request, 'activity/ajouter_type_exercice.html', {'form': form})

@login_required
def modifier_type_exercice(request, id):
    type_exercice = get_object_or_404(TypeExercice, id=id)
    if request.method == 'POST':
        form = TypeExerciceForm(request.POST, instance=type_exercice)
        if form.is_valid():
            form.save()
            messages.success(request, 'Type d\'exercice modifié avec succès!')
            return redirect('activity:detail_type_exercice', id=id)
    else:
        form = TypeExerciceForm(instance=type_exercice)
    return render(request, 'activity/modifier_type_exercice.html', {'form': form, 'type_exercice': type_exercice})

@login_required
def supprimer_type_exercice(request, id):
    try:
        type_exercice = get_object_or_404(TypeExercice, id=id)

        # Vérifier si des activités utilisent ce type
        activites_count = ActiviteExercice.objects.filter(type_exercice=type_exercice).count()

        if activites_count > 0:
            messages.error(request, f'Impossible de supprimer ce type d\'exercice car {activites_count} activité(s) l\'utilisent.')
            return redirect('activity:detail_type_exercice', id=id)

        type_exercice.delete()
        messages.success(request, 'Type d\'exercice supprimé avec succès!')
        return redirect('activity:liste_types_exercice')

    except Http404:
        messages.error(request, f'Le type d\'exercice avec l\'ID {id} n\'existe pas.')
        return redirect('activity:liste_types_exercice')

# ===== API VIEWS =====

def api_activites(request):
    activites = ActiviteExercice.objects.all().values(
        'id', 'individu__nom', 'type_exercice__nom', 'duree_exercice', 'intensite_exercice', 'calories_brulées'
    )
    return JsonResponse(list(activites), safe=False)

def api_types_exercice(request):
    types_exercice = TypeExercice.objects.all().values(
        'id', 'nom', 'type_exercice', 'description'
    )
    return JsonResponse(list(types_exercice), safe=False)